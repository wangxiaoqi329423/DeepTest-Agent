"""从逐项 Pytest 事件独立核验补充实验，纯标准库，无需模型或 WASI。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "reports/final_submission/supplement"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(ok: bool, reason: str):
    if not ok:
        raise ValueError(reason)


def outcomes(folder: Path) -> dict[str, str]:
    result = load(folder / "result.json")
    _, marker, tail = (folder / "stdout.log").read_text(encoding="utf-8").rpartition("\nDEEPTEST_EVENTS=")
    check(bool(marker), f"{folder.name} 日志缺少事件")
    raw = json.loads(tail)
    states = {name: status for name, phase, status, _ in raw["reports"] if phase == "call"}
    check(states == result["outcomes"] and set(states) == set(raw["items"]), "日志与结构化结果不一致")
    return {name.split("::")[-1]: status for name, status in states.items()}


def verify_suite(folder: Path, row: dict):
    cases = load(folder/"plan.json")["cases"]
    target = outcomes(folder)
    variants = outcomes(folder/"evaluation")
    check(len(target)==len(cases) and len(variants)==6*len(cases), "用例数不一致")
    recorded = load(folder/"score.json")
    witnesses = {}
    wrong = []
    for i in range(1,6):
        defect = f"DT-{i:03}"
        found = []
        for j,case in enumerate(cases,1):
            suffix = f"{j:03}_{case['function']}"
            name = "test_m0_" + suffix
            single = f"test_m{i}_" + suffix
            if i == 1 and variants[name] == "failed":
                wrong.append(name)
            if (target[name],variants[name],variants[single]) == ("failed","passed","failed"):
                found.append({"test":name, "round":1, "mutant_test":single})
        witnesses[defect] = found
    ids = [k for k,v in witnesses.items() if v]
    check(witnesses==recorded["evidence"] and wrong==recorded["reference_failures"], "缺陷见证不一致")
    check(row == {"cases":len(cases), "combined_failed":list(target.values()).count("failed"),
                  "detected":len(ids),"ids":ids,"reference_failed":len(wrong)}, "汇总不一致")


def main():
    for group in ("compare","repair"):
        directory = ROOT/group
        summary = load(directory/"summary.json")
        expected = {"original","reviewed"} if group=="repair" else {
            "seed", *(f"pair-{i}-{a}" for i in range(1,4) for a in ("blind","feedback"))}
        check(set(summary)==expected, "缺少实验组")
        for name,row in summary.items():
            verify_suite(directory/name,row)
    protocol = load(ROOT/"responses/protocol.json")
    seed = load(ROOT/"compare/seed/plan.json")["cases"]
    check(seed==protocol["common"]["history"], "公共起点不一致")
    for i in range(1,4):
        for arm in ("blind","feedback"):
            name = f"pair-{i}-{arm}"
            reply = load(ROOT/"responses"/f"{name}.json")
            plan = load(ROOT/"compare"/name/"plan.json")["cases"]
            check(reply["status"]=="ok" and len(reply["cases"])==3 and plan==seed+reply["cases"],
                  "归档回复与实际运行计划不一致")
    before = load(ROOT/"repair/original/plan.json")["cases"]
    after = load(ROOT/"repair/reviewed/plan.json")["cases"]
    for edit in load(ROOT/"repair/changes.json"):
        case = before[edit["index"]-1]
        check(case["expected"]==edit["old"], "旧预期不匹配")
        case["expected"] = edit["new"]
    check(before == after,"契约复核引入了未记录的改动")
    print("OK: 6 model replies, 9 suites, 18 WASI executions; plans and defect witnesses match.")


if __name__ == "__main__":
    main()
