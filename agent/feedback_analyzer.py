"""只用被测快照与本轮证据分析失败，评分器答案不进入提示词。"""
from typing import Literal
from pydantic import Field

from agent.code_analyzer import Record, Text, ask
from agent.controller import Controller
from agent.test_planner import Case, EXCEPTIONS, Plan
from config import AgentError

FailureType = Literal["none", "suspected_program_bug", "test_error", "environment_error", "uncertain"]


class Finding(Record):
    test: Text
    failure_type: FailureType
    failure_reason: Text
    suspected_bug: bool


class Proposal(Case):
    path: Text = Field(description="被测源码路径，必须是输入 source 对象的键。")


class Feedback(Record):
    failure_type: FailureType
    failure_reason: Text
    suspected_bug: bool
    findings: list[Finding]
    missed_test_conditions: list[Text]
    suggested_new_tests: list[Proposal] = Field(max_length=12)
    next_action: Text
    confidence: float = Field(ge=0, le=1)


def review(controller: Controller, sources: dict, plans: dict[str, Plan], generated: str,
           result: dict, last: bool) -> Feedback:
    instruction = (
        "根据函数契约逐项核对失败测试的预期、实际值和源码；失败本身不能证明程序有错。"
        "findings 对每条 failed_tests 使用完整 nodeid 分类，区分测试预期错误、疑似程序缺陷和环境错误。"
        "给出具体盲区和调整理由。最多提出三个针对盲区且输入与历史不同的测试，优先可验证的边界。"
        "path 必须逐字使用 source 的键；next_action 仅说明如何调整测试。"
        "不要修改或删除历史断言。没有新测试时返回空列表。异常名限于：" + ", ".join(sorted(EXCEPTIONS))
    )
    if last:
        instruction += " 本轮为最后一轮，只总结，建议用例列表留空。"
    feedback = ask(controller, instruction, {"source": sources,
        "plan": {p: plan.model_dump() for p, plan in plans.items()},
        "generated": generated, "pytest": result}, Feedback)
    failed = set(result["failed_tests"])
    short = {n.rsplit("::", 1)[-1]: n for n in failed}
    for finding in feedback.findings:
        finding.test = short.get(finding.test, finding.test)
    seen = {f.test for f in feedback.findings}
    if seen != failed or len(seen) != len(feedback.findings):
        raise AgentError("反馈中的失败用例与 Pytest 记录不匹配。")
    return feedback
