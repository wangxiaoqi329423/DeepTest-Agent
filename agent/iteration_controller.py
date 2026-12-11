"""有界的反馈循环。历史用例只追加，模型仅提供结构化建议。"""
import ast
from datetime import datetime, timezone
import json
from pathlib import Path
from time import monotonic
from uuid import uuid4

from openai import DefaultHttpxClient, OpenAI

from agent.code_analyzer import analyze_file
from agent.controller import Controller
from agent.feedback_analyzer import review
from agent.pipeline import save
from agent.test_generator import generate
from agent.test_planner import Case, CumulativePlan, Plan, make_plan
from config import ROOT, AgentError, Settings
from experiments.evaluator import catalog, mutate, score
from tools.file_reader import read_python
from tools.project_scanner import scan_project
from tools.test_runner import execute


class History:
    def __init__(self, sources: dict[str, str]):
        self.parameters = {}
        for path, source in sources.items():
            for node in ast.parse(source, filename=path).body:
                if isinstance(node, ast.FunctionDef):
                    self.parameters[path, node.name] = node.args
        self.keys = set()
        self.cases: dict[str, list[Case]] = {}

    def append(self, proposals: list[tuple[str, Case]]) -> tuple[int, list[dict]]:
        duplicates = []
        before = len(self.keys)
        for path, case in proposals:
            spec = self.parameters.get((path, case.function))
            if spec is None:
                raise AgentError("新增测试指向未分析的文件或函数。")
            # 规范化合法的位置/关键字传参；目标说明、类别及更改预期均不构成新输入。
            args, kwargs = list(case.args), dict(case.kwargs)
            positional = [*spec.posonlyargs, *spec.args]
            if not any(p.arg in kwargs for p in positional[:len(args)]):
                first = len(spec.posonlyargs)
                for i, value in enumerate(args[first:len(positional)], first):
                    kwargs[positional[i].arg] = value
                args = args[:first] + args[len(positional):]
            key = json.dumps([path, case.function, args, kwargs], sort_keys=True, allow_nan=False)
            if key in self.keys:
                duplicates.append({"path": path, **case.model_dump()})
                continue
            self.keys.add(key)
            self.cases.setdefault(path, []).append(case)
        return len(self.keys) - before, duplicates

    def plans(self) -> dict[str, Plan]:
        return {path: CumulativePlan(cases=cases) for path, cases in self.cases.items()}

    def target(self, path: str, function: str) -> str:
        if (path, function) in self.parameters:
            return path
        # 模型有时填入生成文件名。仅在本地 AST 唯一匹配时重新绑定，不访问提供的路径。
        if path in {"generated/test_generated.py", "test_generated.py", "/work/generated/test_generated.py"}:
            matches = [p for p, name in self.parameters if name == function]
            if len(matches) == 1:
                return matches[0]
        raise AgentError("新增测试指向未知或不唯一的被测函数。")


def write_summary(report: Path, stats: dict) -> None:
    lines = ["# 自主测试实验报告", "", f"被测项目：{stats['project']}",
             f"\n终止原因：`{stats['stop_reason']}`。总耗时 {stats['elapsed_seconds']} 秒，"
             f"API 请求 {stats['api_calls']} 次。", "",
             "| 轮次 | 调整理由 | 新增 | 重复 | 通过 | 失败 |",
             "| --- | --- | ---: | ---: | ---: | ---: |"]
    for row in stats["rounds"]:
        reason = row["reason"].replace("|", "｜").replace("\n", " ")
        lines.append(f"| [{row['round']}](round-{row['round']:03d}/) | {reason} | "
                     f"{row['new']} | {row['duplicates']} | {row.get('passed', '—')} | {row.get('failed', '—')} |")
    if stats["defects"]:
        scorecard = stats["defects"]
        lines.extend(["", f"检出 {scorecard['detected']}/{scorecard['total']} 个植入缺陷"
                      f"（{scorecard['rate']:.1%}），漏检 {scorecard['undetected']} 个。",
                      "", "[逐缺陷对照证据](defects.json)"])
    if "message" in stats:
        lines.extend(["", stats["message"]])
    lines.extend(["", "[完整统计](result.json) · [API 请求记录](api_calls.json)"])
    (report / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_auto(project: Path, max_iterations: int = 3) -> dict:
    if max_iterations < 1:
        raise AgentError("最大轮数必须是正整数。")
    root = project.resolve()
    reports = (ROOT / "reports").resolve()
    if root.is_relative_to(reports) or reports.is_relative_to(root):
        raise AgentError("报告目录和被测目录必须互不包含。")
    started = datetime.now(timezone.utc)
    start = monotonic()
    report = reports / (started.strftime("auto-%Y%m%dT%H%M%SZ-") + uuid4().hex[:8])
    report.mkdir(parents=True)
    rows = []
    calls = []
    stats = {"report": str(report), "project": str(root), "started_utc": started.isoformat(),
             "max_iterations": max_iterations, "rounds": rows, "status": "error",
             "defects": None, "stop_reason": "interrupted"}
    round_dir = None
    stage = "scan"
    execution_failure = "environment_error"
    try:
        scan = scan_project(root)
        save(report / "scan.json", scan)
        items = {p: read_python(root, p) for p in scan["python_files"]}
        sources = {p: item["source"] for p, item in items.items()}
        baseline = None
        defects = []
        if root == (ROOT / "workspace/demo_project").resolve():
            if set(sources) != {"example.py"}:
                raise AgentError("受控实验需要原始 demo_project 文件清单。")
            defects = catalog()
            baseline = sources["example.py"]
            sources["example.py"] = mutate(baseline, defects)
            stats["implanted"] = len(defects)
        history = History(sources)
        stage = "configuration"
        settings = Settings.load()
        stats["model"] = settings.model

        def count_request(request):
            calls.append({"stage": stage, "round": len(rows) or 1,
                          "method": request.method, "utc": datetime.now(timezone.utc).isoformat()})

        with OpenAI(api_key=settings.api_key, base_url=settings.base_url, timeout=180,
                    max_retries=0, http_client=DefaultHttpxClient(event_hooks={"request": [count_request]})) as client:
            analyses = {}
            proposals = []
            reason = "根据源码契约建立正常、边界、异常和特殊输入的初始测试集。"
            for number in range(1, max_iterations + 1):
                round_dir = report / f"round-{number:03d}"
                work = round_dir / "work"
                work.mkdir(parents=True)
                row = {"round": number, "reason": reason, "new": 0, "duplicates": 0, "failed_tests": []}
                rows.append(row)
                save(round_dir / "strategy.json", {"reason": reason})
                for path, source in sources.items():
                    dest = work / "source" / path
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(source.encode(items[path]["encoding"]))
                    if number == 1:
                        stage = "analysis"
                        controller = Controller(settings, client)
                        analysis = analyze_file(controller, path, source)
                        if analysis is not None:
                            analyses[path] = analysis.model_dump()
                            stage = "initial_plan"
                            proposals.extend((path, c) for c in make_plan(controller, analysis).cases)
                save(round_dir / "analysis.json", analyses)
                if not analyses:
                    raise AgentError("没有可测试的同步顶层函数。")
                stage = "deduplicate"
                added, duplicates = history.append(proposals)
                row.update(new=added, duplicates=len(duplicates))
                save(round_dir / "proposals.json", [{"path": p, **c.model_dump()} for p, c in proposals])
                save(round_dir / "duplicates.json", duplicates)
                plans = history.plans()
                save(round_dir / "plan.json", {p: v.model_dump() for p, v in plans.items()})
                stage = "generate"
                test_file = work / "generated/test_generated.py"
                names = generate(plans, test_file)
                stage = "execution"
                result = execute(work, round_dir, names)
                save(round_dir / "result.json", result)
                row.update(status=result["status"], failed_tests=result["failed_tests"],
                           passed=result["passed"], failed=result["failed"])
                if result["status"] == "error":
                    # 仅凭 collection error 无法归因给被测代码或测试作者。
                    execution_failure = "uncertain"
                    raise AgentError("Pytest 收集或执行异常，请查看本轮结果和原始日志。")
                stage = "feedback"
                feedback = review(Controller(settings, client), sources, plans,
                                  test_file.read_text(encoding="utf-8"), result, number == max_iterations or not added)
                save(round_dir / "feedback.json", feedback.model_dump())
                reason = feedback.next_action
                proposals = [(history.target(p.path, p.function), Case.model_validate(p.model_dump(exclude={"path"})))
                             for p in feedback.suggested_new_tests] if number < max_iterations and added else []
                if not added:
                    stats["stop_reason"] = "no_new_tests"
                    break
                if number == max_iterations:
                    stats["stop_reason"] = "max_iterations"
                    break
                if not proposals:
                    stats["stop_reason"] = "no_new_tests"
                    break
        if defects:
            stage = "evaluation"
            assessed = score(report, baseline, defects, plans["example.py"], analyses["example.py"], rows)
            stats["defects"] = assessed
            save(report / "defects.json", assessed)
        stats["status"] = "completed"
    except (AgentError, OSError, ValueError, SyntaxError) as exc:
        stats.update(stop_reason=f"{stage}_error", message=str(exc))
        if round_dir and stage in {"generate", "execution"}:
            error_feedback = {"failure_type": "test_error" if stage == "generate" else execution_failure,
                              "failure_reason": str(exc),
                              "suspected_bug": False, "missed_test_conditions": [], "findings": [],
                              "suggested_new_tests": [], "next_action": "停止执行并检查本轮归档。",
                              "confidence": 0.0 if execution_failure == "uncertain" else 1.0}
            save(round_dir / "feedback.json", error_feedback)
            if not (round_dir / "result.json").exists():
                save(round_dir / "result.json", {"status": "error", "message": str(exc)})
    finally:
        stats.update(api_calls=len(calls), elapsed_seconds=round(monotonic() - start, 3),
                     finished_utc=datetime.now(timezone.utc).isoformat(),
                     new_tests=sum(r["new"] for r in rows), duplicates=sum(r["duplicates"] for r in rows))
        save(report / "api_calls.json", calls)
        save(report / "result.json", stats)
        write_summary(report, stats)
    return stats
