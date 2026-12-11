"""本地盲评。参考版本和每个单缺陷版本使用相同的累计用例。"""
import json
from pathlib import Path

from agent.pipeline import save
from agent.test_generator import generate
from agent.test_planner import Plan
from config import ROOT, AgentError
from tools.test_runner import execute


def catalog() -> list[dict]:
    return json.loads((ROOT / "experiments/demo_defects.json").read_text(encoding="utf-8"))


def mutate(source: str, defects: list[dict]) -> str:
    for defect in defects:
        if source.count(defect["correct"]) != 1:
            raise AgentError(f"无法唯一定位 {defect['id']} 的植入位置；请复核演示基线。")
        source = source.replace(defect["correct"], defect["mutated"])
    return source


def score(report: Path, baseline: str, defects: list[dict], plan: Plan,
          analysis: dict, rounds: list[dict]) -> dict:
    archive = report / "evaluation"
    work = archive / "work"
    variants = {"reference": baseline, **{d["id"].replace("-", "_"): mutate(baseline, [d]) for d in defects}}
    plans = {}
    for variant, source in variants.items():
        path = variant + "/example.py"
        dest = work / "source" / path
        dest.parent.mkdir(parents=True)
        dest.write_text(source, encoding="utf-8")
        plans[path] = plan
    save(archive / "manifest.json", defects)
    save(archive / "plan.json", {p: plan.model_dump() for p in plans})
    save(archive / "analysis.json", {p: analysis for p in plans})
    names = generate(plans, work / "generated/test_generated.py")
    result = execute(work, archive, names)
    save(archive / "result.json", result)
    if result["status"] == "error":
        raise AgentError("独立缺陷对照执行不完整，无法评分。")
    states = {key.split("::")[-1]: value for key, value in result["outcomes"].items()}
    size = len(plan.cases)
    observations = {}
    for row in rounds:
        for name in row["failed_tests"]:
            observations.setdefault(name.split("::")[-1], row["round"])
    evidence = {}
    for index, defect in enumerate(defects, 1):
        witnesses = []
        for i in range(size):
            ref = names[i]
            mutant = names[index * size + i]
            if states[ref] == "passed" and states[mutant] == "failed" and ref in observations:
                witnesses.append({"test": ref, "round": observations[ref], "mutant_test": mutant})
        evidence[defect["id"]] = witnesses
    detected = sum(bool(w) for w in evidence.values())
    return {"total": len(defects), "detected": detected, "undetected": len(defects) - detected,
            "rate": detected / len(defects), "evidence": evidence,
            "reference_failures": [name for name in names[:size] if states[name] != "passed"]}
