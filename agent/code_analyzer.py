"""静态核对函数签名，再交给 DeepSeek 分析行为。"""
import ast
import json
import keyword
from pathlib import Path
from typing import Annotated, TypeVar

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError

from agent.controller import Controller
from config import AgentError

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
M = TypeVar("M", bound=BaseModel)


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Parameter(Record):
    name: Text
    type: Text


class Function(Record):
    name: Text
    parameters: list[Parameter]
    returns: Text
    logic: Text
    exceptions: list[Text]
    boundaries: list[Text]


class Analysis(Record):
    functions: list[Function] = Field(min_length=1)


def ask(controller: Controller, instruction: str, payload: dict, schema: type[M]) -> M:
    def validate(data: dict) -> None:
        try:
            schema.model_validate(data)
        except ValidationError as exc:
            detail = exc.errors(include_input=False, include_url=False)[0]
            raise AgentError(f"模型 JSON 无效：{detail['loc']} {detail['msg']}") from exc

    prompt = instruction + "\n严格匹配此 JSON Schema：" + json.dumps(schema.model_json_schema())
    prompt += "\n输入资料：" + json.dumps(payload, ensure_ascii=False)
    return schema.model_validate(controller.chat(prompt, validate))


def module_name(path: str) -> str:
    parts = list(Path(path).with_suffix("").parts)
    if parts[0] == "src" and len(parts) > 1:
        parts.pop(0)
    if parts[-1] == "__init__":
        parts.pop()
    if not parts or any(not p.isidentifier() or keyword.iskeyword(p) for p in parts):
        raise AgentError(f"文件无法作为可导入模块使用：{path}")
    return ".".join(parts)


def analyze_file(controller: Controller, path: str, source: str) -> Analysis | None:
    try:
        tree = ast.parse(source, filename=path)
    except SyntaxError as exc:
        raise AgentError(f"{path} 第 {exc.lineno} 行存在语法错误。") from exc
    signatures = {}
    for node in tree.body:
        if isinstance(node, ast.AsyncFunctionDef):
            raise AgentError(f"{path} 的异步函数 {node.name} 需要异步测试运行器。")
        if isinstance(node, ast.FunctionDef):
            args = node.args
            params = [*args.posonlyargs, *args.args, args.vararg, *args.kwonlyargs, args.kwarg]
            signatures[node.name] = [p.arg for p in params if p]
    if not signatures:
        return None
    analysis = ask(controller, "分析列出的全部模块级函数；参数名不带星号，类型不明填写 unknown。"
                   "给出返回值、主要逻辑、异常和边界。", {"path": path, "source": source,
                   "signatures": signatures}, Analysis)
    actual = {f.name: [p.name for p in f.parameters] for f in analysis.functions}
    if actual != signatures or len(actual) != len(analysis.functions):
        raise AgentError(f"{path} 模型列出的函数或参数与 AST 不符。")
    return analysis
