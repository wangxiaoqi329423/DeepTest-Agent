"""一次性扫描、分析、计划、生成、执行并保留实验记录。"""
from datetime import datetime, timezone
from importlib.metadata import version
import json
from pathlib import Path
import sys
from time import monotonic
from uuid import uuid4

from openai import OpenAI

from agent.code_analyzer import Analysis, analyze_file, module_name
from agent.controller import Controller
from agent.test_generator import generate
from agent.test_planner import CumulativePlan, make_plan
from config import ROOT, AgentError, Settings
from tools.file_reader import read_python
from tools.project_scanner import scan_project
from tools.test_runner import execute


def save(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def run_project(project: Path, *, replay: Path | None = None) -> dict:
    root = project.resolve()
    reports = (ROOT / "reports").resolve()
    if replay is not None:
        replay = replay.resolve()
        root = (replay / "work/source").resolve()
        auto_archive = (replay.parent.parent == reports and replay.parent.name.startswith("auto-")
                        and (replay.name == "evaluation" or replay.name.startswith("round-")))
        if (replay.parent != reports and not auto_archive) or not root.is_relative_to(replay):
            raise AgentError("复验只接受 reports 中单次实验的目录。")
    elif reports.is_relative_to(root) or root.is_relative_to(reports):
        raise AgentError("被测项目与报告目录必须互不包含，以免修改原项目或扫描历史报告。")
    start = datetime.now(timezone.utc)
    clock = monotonic()
    report = reports / (start.strftime("%Y%m%dT%H%M%SZ-") + uuid4().hex[:10])
    work = report / "work"
    work.mkdir(parents=True)
    result = {"report": str(report), "started_utc": start.isoformat(), "project": str(root),
              "stage": "scan", "status": "error", "host_python": sys.version.split()[0],
              "pytest_version": version("pytest")}
    try:
        scan = scan_project(root)
        save(report / "scan.json", scan)
        files = {}
        for path in scan["python_files"]:
            item = read_python(root, path)
            files[path] = item["source"]
            dest = work / "source" / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(item["source"].encode(item["encoding"]))
        if not files:
            raise AgentError("被测目录没有 Python 源文件。")
        analyses, plans = {}, {}
        if replay is not None:
            result.update(stage="replay", replay_of=replay.name)
            old_analysis = json.loads((replay / "analysis.json").read_text(encoding="utf-8"))
            old_plan = json.loads((replay / "plan.json").read_text(encoding="utf-8"))
            if not isinstance(old_plan, dict) or set(old_plan) != set(old_analysis) or not old_plan.keys() <= files.keys():
                raise AgentError("归档分析、计划与源码快照不匹配。")
            for path in old_plan:
                analyses[path] = Analysis.model_validate(old_analysis[path]).model_dump()
                plans[path] = CumulativePlan.model_validate(old_plan[path])
        else:
            result["stage"] = "model_configuration"
            settings = Settings.load()
            result["model"] = settings.model
            with OpenAI(api_key=settings.api_key, base_url=settings.base_url,
                        timeout=120.0, max_retries=0) as client:
                for path, source in files.items():
                    result.update(stage="analysis", current_file=path)
                    controller = Controller(settings, client)
                    analysis = analyze_file(controller, path, source)
                    if analysis is None:
                        continue
                    module_name(path)
                    analyses[path] = analysis.model_dump()
                    save(report / "analysis.json", analyses)
                    result["stage"] = "plan"
                    plans[path] = make_plan(controller, analysis)
                    save(report / "plan.json", {p: plan.model_dump() for p, plan in plans.items()})
        if not plans:
            raise AgentError("未发现可测试的模块级同步函数。")
        if replay:
            save(report / "analysis.json", analyses)
            save(report / "plan.json", {p: plan.model_dump() for p, plan in plans.items()})
        result["stage"] = "generate"
        names = generate(plans, work / "generated/test_generated.py")
        result.update(stage="pytest", planned=len(names))
        result.update(execute(work, report, names))
        result["stage"] = "finished"
    except (AgentError, OSError, ValueError, SyntaxError) as exc:
        result["message"] = str(exc)
    finally:
        result["elapsed_seconds"] = round(monotonic() - clock, 3)
        result["finished_utc"] = datetime.now(timezone.utc).isoformat()
        save(report / "result.json", result)
    return result
