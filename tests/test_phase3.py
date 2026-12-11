"""有界循环的离线回归；真实模型和 WASI 的验收记录位于 reports。"""
import json
from pathlib import Path

import pytest

from agent import iteration_controller as loop
from agent.code_analyzer import Analysis
from agent.feedback_analyzer import Feedback, Proposal
from agent.test_planner import Case, Plan
from config import AgentError, Settings
from experiments.evaluator import catalog, mutate, score


def case(x: int) -> Case:
    return Case(function="inc", goal="检查返回值", category="normal", args=[x], kwargs={},
                expected={"kind": "equals", "value": x + 1})


def test_duplicate_preserves_original_expectation():
    h = loop.History({"m.py": "def inc(x): return x + 1"})
    first = case(1)
    changed = case(9)
    changed.args = []
    changed.kwargs = {"x": 1}
    new, duplicates = h.append([("m.py", first), ("m.py", changed)])
    assert new == len(duplicates) == 1
    assert h.plans()["m.py"].cases == [first]


def test_feedback_target_resolution():
    h = loop.History({"m.py": "def inc(x): return x + 1"})
    assert h.target("generated/test_generated.py", "inc") == "m.py"
    with pytest.raises(AgentError):
        h.target("../m.py", "inc")
    h = loop.History({"a.py": "def inc(): pass", "b.py": "def inc(): pass"})
    with pytest.raises(AgentError):
        h.target("test_generated.py", "inc")


@pytest.fixture
def offline(tmp_path, monkeypatch):
    project = tmp_path / "subject"
    project.mkdir()
    (project / "m.py").write_text("def inc(x): return x+1", encoding="utf-8")
    monkeypatch.setattr(loop, "ROOT", tmp_path)
    monkeypatch.setattr(Settings, "load", lambda: Settings("offline-test", "https://test.invalid", "fixture"))
    monkeypatch.setattr(loop, "analyze_file", lambda *args: Analysis.model_validate({"functions": [
        {"name": "inc", "parameters": [{"name": "x", "type": "int"}], "returns": "int",
         "logic": "加一", "exceptions": [], "boundaries": []}]}))
    monkeypatch.setattr(loop, "make_plan", lambda *args: Plan(cases=[case(1)]))
    return project


@pytest.mark.parametrize(("limit", "proposal", "reason", "adds", "duplicates"), [
    (1, 2, "max_iterations", [1], 0),
    (2, 2, "max_iterations", [1, 1], 0),
    (3, 1, "no_new_tests", [1, 0], 1),
])
def test_bounded_feedback(offline, monkeypatch, limit, proposal, reason, adds, duplicates):
    def review(*args):
        new = Proposal(**case(proposal).model_dump(), path="m.py")
        return Feedback(failure_type="uncertain", failure_reason="核实失败预期", suspected_bug=False,
                        findings=[], missed_test_conditions=["相邻值"], suggested_new_tests=[new],
                        next_action="加入相邻输入验证", confidence=0.5)

    def execute(work, archive, names):
        return {"status": "failed", "failed_tests": [names[0]], "passed": len(names)-1, "failed": 1}

    monkeypatch.setattr(loop, "review", review)
    monkeypatch.setattr(loop, "execute", execute)
    report = loop.run_auto(offline, limit)
    assert report["stop_reason"] == reason
    assert report["api_calls"] == 0
    assert [r["new"] for r in report["rounds"]] == adds
    assert report["duplicates"] == duplicates
    for row in report["rounds"]:
        archive = Path(report["report"]) / f"round-{row['round']:03d}"
        plan = json.loads((archive / "plan.json").read_text(encoding="utf-8"))
        assert plan["m.py"]["cases"][0] == case(1).model_dump()
        assert (archive / "feedback.json").is_file()
        assert row["failed_tests"] == ["test_m0_001_inc"]


def test_environment_failure_stops_before_feedback(offline, monkeypatch):
    def unavailable(*args):
        raise AgentError("WASI 隔离不可用")

    monkeypatch.setattr(loop, "execute", unavailable)
    monkeypatch.setattr(loop, "review", lambda *args: pytest.fail("环境异常后调用了模型"))
    stats = loop.run_auto(offline)
    assert stats["stop_reason"] == "execution_error" and len(stats["rounds"]) == 1
    path = Path(stats["report"]) / "round-001/feedback.json"
    assert json.loads(path.read_text(encoding="utf-8"))["failure_type"] == "environment_error"


def test_mutants_separate_from_subject():
    original = (loop.ROOT / "workspace/demo_project/example.py").read_text(encoding="utf-8")
    defects = catalog()
    assert len({d["id"] for d in defects}) == 5
    for defect in defects:
        assert defect["mutated"] in mutate(original, [defect])
    with pytest.raises(AgentError):
        mutate("unrelated", defects)


def test_evaluator_positive_and_negative_controls(tmp_path):
    """人工控制组独立于模型实验，验证漏报与误报的计分规则。"""
    original = (loop.ROOT / "workspace/demo_project/example.py").read_text(encoding="utf-8")
    defects = catalog()
    cases = []
    for function, argument, kind, value in (
        ("mean", [], "raises", "ValueError"), ("mean", [1, 2], "equals", 1.5),
        ("normalize_spaces", "a\tb", "equals", "a b"), ("normalize_spaces", "", "equals", ""),
        ("unique_in_order", [2, 1, 2], "equals", [2, 1]),
        ("mean", [4], "equals", 99),  # 正确版本也失败，不应被任何缺陷计入。
    ):
        cases.append(Case(function=function, goal="评分器校准", args=[argument], kwargs={},
                          expected={"kind": kind, "value": value}, category="boundary"))
    plan = Plan(cases=cases)
    work = tmp_path / "work"
    (work / "source").mkdir(parents=True)
    (work / "source/example.py").write_text(mutate(original, defects), encoding="utf-8")
    names = loop.generate({"example.py": plan}, work / "generated/test_generated.py")
    run = loop.execute(work, tmp_path, names)
    assert run["failed"] == 6
    assessed = score(tmp_path, original, defects, plan, {}, [{"round": 1, "failed_tests": run["failed_tests"]}])
    assert assessed["detected"] == 5 and assessed["undetected"] == 0
    assert assessed["reference_failures"] == [names[-1]]
    for witnesses in assessed["evidence"].values():
        assert len(witnesses) == 1 and witnesses[0]["test"] != names[-1]
