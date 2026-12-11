from pathlib import Path

import pytest
from pydantic import ValidationError

from agent.test_generator import generate
from agent.test_planner import Expected, Plan
from tools.test_runner import execute
from tools.result_parser import parse_result
from agent.code_analyzer import Analysis
from config import AgentError


def test_real_pytest_mixed_results(tmp_path: Path):
    work = tmp_path / "work"
    source = work / "source"
    source.mkdir(parents=True)
    (source / "subject.py").write_text("def twice(x):\n    return x * 2\n", encoding="utf-8")
    # 固定一个故意写错的预期，验证真实断言失败被正确归档。
    plan = Plan.model_validate({"cases": [
        {"function": "twice", "goal": "验证倍数", "category": "normal", "args": [2], "kwargs": {},
         "expected": {"kind": "equals", "value": value}} for value in (4, 5)]})
    names = generate({"subject.py": plan}, work / "generated/test_generated.py")
    result = execute(work, tmp_path, names)
    assert (result["exit_code"], result["total"], result["passed"], result["failed"]) == (1, 2, 1, 1)
    assert result["failed_tests"][0].endswith(names[-1])
    assert "AssertionError" in result["details"][0]["message"] or "assert" in result["details"][0]["message"]


def test_reject_non_exception_or_code():
    with pytest.raises(ValidationError):
        Expected(kind="raises", value="print('arbitrary code')")


def test_strict_analysis_schema():
    with pytest.raises(ValidationError):
        Analysis.model_validate({"functions": [{"name": "mean", "parameters": "values"}]})


def test_collection_error_and_incomplete_log():
    payload = '{"items":[],"reports":[["generated.py","collect","failed","ImportError"]],"seconds":0.1}'
    result = parse_result("\nDEEPTEST_EVENTS=" + payload, 2, ["test_one"])
    assert result["status"] == "error" and result["error"] == 1
    assert result["collected"] == 0
    assert result["details"][0]["message"] == "ImportError"
    with pytest.raises(AgentError, match="完整事件"):
        parse_result("partial", 3, ["test_one"])
