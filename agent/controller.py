import json
from collections.abc import Callable
from pathlib import Path
from typing import TypeVar

from openai import APIConnectionError, APIError, APIStatusError, APITimeoutError, OpenAI
from openai.types.chat import ChatCompletionMessageParam

from agent import prompts
from config import AgentError, Settings
from tools.file_reader import read_python
from tools.project_scanner import scan_project

T = TypeVar("T")


def request(operation: Callable[[], T]) -> T:
    try:
        return operation()
    except APITimeoutError as exc:
        raise AgentError("API 请求超时，请检查网络或稍后再试。") from exc
    except APIConnectionError as exc:
        raise AgentError("无法连接 API，请检查 Base URL、网络及代理。") from exc
    except APIStatusError as exc:
        hints = {400: "请检查模型名、上下文长度及 JSON 模式支持。", 401: "请检查 API Key。",
                 402: "请检查账户余额。", 403: "请检查账户权限。",
                 404: "请检查 Base URL 和模型名。", 422: "请检查请求参数。",
                 429: "已达到服务限额，请稍后再试。"}
        raise AgentError(f"API 返回 HTTP {exc.status_code}。"
                         + hints.get(exc.status_code, "请检查服务状态。")) from exc
    except APIError as exc:
        raise AgentError("API 响应异常，请确认端点兼容 OpenAI SDK。") from exc


def parse_object(content: str) -> dict:
    try:
        result = json.loads(content)
    except ValueError as exc:
        raise AgentError("模型返回的内容无法解析为 JSON。") from exc
    if not isinstance(result, dict):
        raise AgentError("模型应返回 JSON 对象。")
    return result


class Controller:
    def __init__(self, settings: Settings, client: OpenAI):
        self.settings = settings
        self.client = client
        self.messages: list[ChatCompletionMessageParam] = [{"role": "system", "content": prompts.SYSTEM}]

    def models(self) -> list[str]:
        page = request(self.client.models.list)
        return [model.id for model in page.data]

    def chat(self, prompt: str, validate: Callable[[dict], None]) -> dict:
        if not self.settings.model:
            try:
                available = "、".join(self.models()) or "服务未列出可用模型"
            except AgentError as exc:
                raise AgentError(f"模型列表查询失败。{exc} 请核实账号可用模型并填写 DEEPSEEK_MODEL。") from exc
            raise AgentError(f"请填写 DEEPSEEK_MODEL 后再运行。模型列表：{available}")
        messages: list[ChatCompletionMessageParam] = [*self.messages, {"role": "user", "content": prompt}]
        reply = request(lambda: self.client.chat.completions.create(
            model=self.settings.model, messages=messages, response_format={"type": "json_object"},
            stream=False))
        if not reply.choices or reply.choices[0].finish_reason != "stop":
            raise AgentError("模型未返回完整回答，请检查输出限制或服务端状态。")
        content = reply.choices[0].message.content or ""
        result = parse_object(content)
        validate(result)
        # 只保留成功且通过结构校验的轮次，避免将失败结果送入下轮。
        self.messages = [*messages, {"role": "assistant", "content": content}]
        return result

    def check_api(self) -> dict:
        def validate(result: dict) -> None:
            methods = result.get("methods")
            if not isinstance(methods, list) or len(methods) != 3 or not all(
                isinstance(item, dict) and all(isinstance(item.get(k), str) and item[k].strip()
                                               for k in ("name", "description")) for item in methods
            ) or len({item["name"].strip().casefold() for item in methods}) != 3:
                raise AgentError("JSON 应包含三种名称不同、说明非空的测试方法。")

        return self.chat(prompts.CHECK, validate)

    def analyze(self, task: str, directory: Path, filename: str | None) -> dict:
        if not task.strip():
            raise AgentError("请输入测试任务。")
        context = {"task": task, "project": scan_project(directory)}
        if filename is not None:
            context["file"] = read_python(directory, filename)

        def validate(result: dict) -> None:
            if not isinstance(result.get("analysis"), str) or not result["analysis"].strip():
                raise AgentError("JSON 缺少非空的 analysis 字段。")

        return self.chat(prompts.ANALYSIS + "\n" + json.dumps(context, ensure_ascii=False), validate)
