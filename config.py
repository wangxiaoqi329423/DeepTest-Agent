"""应用配置和可直接展示给用户的错误。"""
import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parent


class AgentError(Exception):
    """命令执行失败，可安全展示错误消息。"""


@dataclass(frozen=True)
class Settings:
    api_key: str = field(repr=False)
    base_url: str
    model: str

    @classmethod
    def load(cls, path: Path = ROOT / ".env") -> "Settings":
        try:
            values = dotenv_values(path, encoding="utf-8-sig", interpolate=False)
        except (OSError, UnicodeError) as exc:
            raise AgentError("无法读取 .env，请检查权限并使用 UTF-8 编码。") from exc

        def get(name: str) -> str:
            return (os.environ.get(name, values.get(name)) or "").strip()

        key, url, model = map(get, ("DEEPSEEK_API_KEY", "DEEPSEEK_BASE_URL", "DEEPSEEK_MODEL"))
        missing = [name for name, value in (("DEEPSEEK_API_KEY", key), ("DEEPSEEK_BASE_URL", url)) if not value]
        if missing:
            raise AgentError("请在 .env 或环境变量中填写 " + "、".join(missing))
        try:
            endpoint = urlsplit(url)
            valid = endpoint.scheme == "https" and endpoint.hostname and not (
                endpoint.username or endpoint.password or endpoint.fragment or endpoint.query
            )
            _ = endpoint.port  # 提前检查端口格式。
        except ValueError:
            valid = False
        if not valid:
            raise AgentError("DEEPSEEK_BASE_URL 应为有效的 HTTPS API 根地址。")
        return cls(key, url, model)
