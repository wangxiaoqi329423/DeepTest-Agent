"""用声明式数据描述测试点，预期值和异常有不同的校验规则。"""
import math
from typing import Literal
from pydantic import Field, JsonValue, model_validator

from agent.code_analyzer import Analysis, Record, Text, ask
from agent.controller import Controller
from config import AgentError

EXCEPTIONS = {"ValueError", "TypeError", "IndexError", "KeyError", "AttributeError",
              "ZeroDivisionError", "OverflowError", "RuntimeError", "ArithmeticError",
              "AssertionError", "NotImplementedError", "OSError", "UnicodeError"}


class Expected(Record):
    kind: Literal["equals", "raises", "approx"]
    value: JsonValue

    @model_validator(mode="after")
    def check_value(self):
        if self.kind == "raises" and (not isinstance(self.value, str) or self.value not in EXCEPTIONS):
            raise ValueError("异常类型不在支持范围内")
        if self.kind == "approx" and (type(self.value) not in (int, float) or not math.isfinite(self.value)):
            raise ValueError("近似比较需要有限数值")
        return self


class Case(Record):
    function: Text
    goal: Text
    category: Literal["normal", "boundary", "invalid", "special"]
    args: list[JsonValue]
    kwargs: dict[str, JsonValue]
    expected: Expected


class Plan(Record):
    cases: list[Case] = Field(min_length=1, max_length=120)


class CumulativePlan(Plan):
    """单次模型输出有数量上限，跨轮归档必须保留全部历史。"""
    cases: list[Case] = Field(min_length=1)


def make_plan(controller: Controller, analysis: Analysis) -> Plan:
    plan = ask(controller, "生成紧凑的可执行测试计划，优先依据函数契约推导预期。覆盖每个函数，"
               "整个计划覆盖 normal、boundary、invalid、special 四类。args 和 kwargs 使用 JSON 数据。"
               "raises 的 value 仅能用以下内置异常名：" + ", ".join(sorted(EXCEPTIONS)),
               analysis.model_dump(), Plan)
    if {c.function for c in plan.cases} != {f.name for f in analysis.functions}:
        raise AgentError("测试计划必须且只能覆盖分析中的函数。")
    if {c.category for c in plan.cases} != {"normal", "boundary", "invalid", "special"}:
        raise AgentError("测试计划缺少正常、边界、异常或特殊输入类别。")
    return plan
