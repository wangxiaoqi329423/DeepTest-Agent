"""从经过校验的计划生成固定形状的 Pytest 用例，不接受自由格式代码。"""
import ast
from pathlib import Path

from agent.code_analyzer import module_name
from agent.test_planner import Plan


def generate(plans: dict[str, Plan], destination: Path) -> list[str]:
    lines = ["import importlib", "import pytest", ""]
    names = []
    for index, (path, plan) in enumerate(plans.items()):
        module = module_name(path)
        alias = f"subject_{index}"
        lines.append(f"{alias} = importlib.import_module({module!r})")
        # 同名系统包或路径冲突应在收集阶段明确失败。
        lines.append(f"if {alias}.__file__ != {('/work/source/' + path)!r}:")
        lines.append(f"    raise ImportError('模块路径冲突：' + str({alias}.__file__))")
        for number, case in enumerate(plan.cases, 1):
            name = f"test_m{index}_{number:03d}_{case.function}"
            if not case.function.isidentifier():
                raise ValueError("函数名必须是合法标识符")
            names.append(name)
            call = f"getattr({alias}, {case.function!r})(*{case.args!r}, **{case.kwargs!r})"
            lines.extend(["", "", f"def {name}():"])
            if case.expected.kind == "raises":
                lines.extend([f"    with pytest.raises({case.expected.value}):", f"        {call}"])
            else:
                expected = repr(case.expected.value)
                if case.expected.kind == "approx":
                    expected = f"pytest.approx({expected})"
                lines.append(f"    assert {call} == {expected}")
    source = "\n".join(lines) + "\n"
    compile(ast.parse(source), str(destination), "exec")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(source, encoding="utf-8")
    return names
