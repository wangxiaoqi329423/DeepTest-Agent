"""有无执行反馈的配对实验，以及冻结输入的契约预期修订实验。"""
import argparse
import json
from pathlib import Path
import sys
from time import monotonic
from zipfile import ZipFile

from openai import OpenAI
from pydantic import Field

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agent.code_analyzer import Record, ask
from agent.controller import Controller
from agent.iteration_controller import History
from agent.pipeline import save
from agent.test_generator import generate
from agent.test_planner import Case, Expected, Plan
from config import Settings
from experiments.evaluator import catalog, score
from tools.test_runner import execute

RUN = "auto-20261208T093653Z-a06c5073"
PROMPT = ("在给定历史测试之外，为 mean、normalize_spaces、unique_in_order 各设计一个新输入及契约断言。"
          "每个函数恰好一项。避免与历史输入重复，使用标准 JSON；raises 只写内置异常名称。"
          "若给出了历史执行观察，可据此寻找测试盲区。")


class Three(Record):
    cases: list[Case] = Field(min_length=3, max_length=3)


def frozen():
    with ZipFile(ROOT / "reports/final_evaluation/evidence.zip") as z:
        def read(path):
            return z.read(f"{RUN}/{path}").decode("utf-8").replace("\r\n", "\n")
        inputs = json.loads(read("round-002/plan.json"))["example.py"]["cases"]
        events = json.loads(read("round-002/result.json"))
        names = list(events["outcomes"])
        # 各函数的首两例，加上第一个历史失败，使两组有完全相同的起点。
        indices = sorted({i for f in {c["function"] for c in inputs}
                          for i in [j for j,c in enumerate(inputs) if c["function"] == f][:2]}
                         | {next(i for i,n in enumerate(names) if events["outcomes"][n]=="failed")})
        for i in indices:
            assert names[i].endswith(f"_{i+1:03}_{inputs[i]['function']}")
        observed = [{"case": j+1, "outcome": events["outcomes"][names[i]],
                     "details": [d["message"] for d in events["details"] if d["test"] == names[i]]}
                    for j,i in enumerate(indices)]
        return (read("round-002/work/source/example.py"), read("evaluation/work/source/reference/example.py"),
                json.loads(read("round-002/analysis.json"))["example.py"],
                [Case.model_validate(inputs[i]) for i in indices], observed,
                Plan.model_validate(json.loads(read("round-003/plan.json"))["example.py"]))


def propose(out: Path) -> None:
    source, _, _, seed, observed, _ = frozen()
    settings = Settings.load()
    common = {"source": source, "history": [c.model_dump() for c in seed]}
    save(out/"protocol.json", {"archive": RUN, "prompt": PROMPT, "common": common,
         "observations": observed, "pairs": 3, "budget_per_arm": 3, "model": settings.model})
    with OpenAI(api_key=settings.api_key, base_url=settings.base_url, timeout=180, max_retries=0) as client:
        for pair in range(1,4):
            order = ["blind","feedback"] if pair % 2 else ["feedback","blind"]
            for arm in order:
                path = out/f"pair-{pair}-{arm}.json"
                start = monotonic()
                payload = dict(common)
                if arm == "feedback":
                    payload["observations"] = observed
                record = {"arm": arm, "pair": pair, "status": "error"}
                try:
                    reply = ask(Controller(settings,client), PROMPT, payload, Three)
                    record.update(status="ok", cases=[c.model_dump() for c in reply.cases])
                except Exception as exc:
                    record["error_type"] = type(exc).__name__
                    raise
                finally:
                    save(path, dict(record, seconds=round(monotonic()-start,3)))
                print(path.name, flush=True)


def contract_review(plan: Plan) -> tuple[Plan,list]:
    # 两条可独立从文档字符串确定的空输入规则；其他输入保留原预期。
    revised = plan.model_copy(deep=True)
    changes = []
    for i, case in enumerate(revised.cases, 1):
        key = {"mean":"values","normalize_spaces":"text"}.get(case.function)
        if key is None:
            continue
        if len(case.args)==1 and not case.kwargs:
            value = case.args[0]
        elif not case.args and set(case.kwargs)=={key}:
            value = case.kwargs[key]
        else:
            continue
        if case.function=="mean" and value==[]:
            expected = Expected(kind="raises",value="ValueError")
        elif case.function=="normalize_spaces" and value=="":
            expected = Expected(kind="equals",value="")
        else:
            continue
        if case.expected != expected:
            changes.append({"index":i,"old":case.expected.model_dump(),"new":expected.model_dump()})
            case.expected = expected
    return revised,changes


def assess(folder, plan, source, reference, analysis):
    work = folder/"work"
    (work/"source").mkdir(parents=True)
    (work/"source/example.py").write_text(source,encoding="utf-8")
    save(folder/"plan.json",plan.model_dump())
    names = generate({"example.py":plan},work/"generated/test_generated.py")
    result = execute(work,folder,names)
    save(folder/"result.json",result)
    if result["status"]=="error":
        raise RuntimeError("组合版运行不完整")
    scores = score(folder,reference,catalog(),plan,analysis,[dict(round=1,failed_tests=result["failed_tests"])])
    save(folder/"score.json",scores)
    return {"cases":len(plan.cases),"combined_failed":result["failed"],"detected":scores["detected"],
            "ids":[k for k,v in scores["evidence"].items() if v],"reference_failed":len(scores["reference_failures"])}


def evaluate(out: Path, responses: Path | None) -> None:
    source,reference,analysis,seed,_,historical = frozen()
    plans = {}
    if responses:
        for pair in range(1,4):
            for arm in ("blind","feedback"):
                name = f"pair-{pair}-{arm}"
                reply = json.loads((responses/f"{name}.json").read_text("utf-8"))
                proposals = Three.model_validate({"cases":reply["cases"]}).cases
                history = History({"example.py":source})
                history.append([("example.py",c) for c in seed])
                history.append([("example.py",c) for c in proposals])
                plans[name] = history.plans()["example.py"]
        plans["seed"] = Plan(cases=seed)
    else:
        plans["original"] = historical
        plans["reviewed"],changes = contract_review(historical)
        save(out/"changes.json",changes)
    summary = {}
    for name,plan in plans.items():
        summary[name] = assess(out/name,plan,source,reference,analysis)
        save(out/"summary.json",summary)
        print(name,summary[name],flush=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["propose","compare","repair"])
    parser.add_argument("output",type=Path)
    parser.add_argument("--responses",type=Path)
    args = parser.parse_args()
    if args.mode=="compare" and not args.responses:
        parser.error("compare 需要 --responses")
    args.output.mkdir(parents=True,exist_ok=False)
    if args.mode=="propose":
        propose(args.output)
    else:
        evaluate(args.output,args.responses if args.mode=="compare" else None)
