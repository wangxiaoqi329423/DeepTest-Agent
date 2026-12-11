"""按测试身份合并 Pytest 的收集、准备、调用和清理事件。"""
import json

from config import AgentError


def parse_result(stdout: str, exit_code: int, expected_names: list[str]) -> dict:
    _, marker, payload = stdout.rpartition("\nDEEPTEST_EVENTS=")
    if not marker:
        raise AgentError("未收到 Pytest 完整事件记录，请查看原始日志。")
    data = json.loads(payload)
    states = {name: "incomplete" for name in data["items"]}
    details = []
    for nodeid, phase, outcome, message in data["reports"]:
        if outcome == "failed":
            status = "failed" if phase == "call" else "error"
            if states.get(nodeid) != "error":
                states[nodeid] = status
            details.append({"test": nodeid, "phase": phase, "message": message})
        elif states.get(nodeid) == "incomplete":
            if outcome == "skipped":
                states[nodeid] = "skipped"
            elif phase == "call" and outcome == "passed":
                states[nodeid] = "passed"
    names = [item.rsplit("::", 1)[-1] for item in data["items"]]
    complete = sorted(names) == sorted(expected_names) and "incomplete" not in states.values()
    counts = {s: list(states.values()).count(s) for s in ("passed", "failed", "error", "skipped")}
    return {"status": "passed" if complete and exit_code == 0 and counts["passed"] == len(names)
            else "failed" if complete and exit_code == 1 else "error",
            "exit_code": exit_code, "total": len(states), "collected": len(names), **counts,
            "failed_tests": [n for n, state in states.items() if state == "failed"],
            "outcomes": states, "details": details, "pytest_seconds": data["seconds"]}
