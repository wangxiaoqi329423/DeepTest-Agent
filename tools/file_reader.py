import io
import tokenize
from pathlib import Path

from config import AgentError
from tools.project_scanner import project_root

MAX_BYTES = 256 * 1024


def read_python(directory: Path, filename: str) -> dict[str, str]:
    relative = Path(filename)
    if relative.anchor or ".." in relative.parts or ":" in filename:
        raise AgentError("只允许项目内的相对文件路径。")
    try:
        root = project_root(directory)
        path = (root / relative).resolve(strict=True)
        if not path.is_relative_to(root):
            raise AgentError("文件位于项目目录之外。")
        if relative.suffix.lower() != ".py" or path.suffix.lower() != ".py" or not path.is_file():
            raise AgentError("请选择普通 Python 源文件（.py）。")
        with path.open("rb") as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise AgentError("源码超过 256 KiB 读取上限。")
        # 按 Python 自身的规则识别 BOM、编码声明和默认 UTF-8。
        encoding, _ = tokenize.detect_encoding(io.BytesIO(data).readline)
        source = data.decode(encoding)
    except (SyntaxError, UnicodeError, LookupError) as exc:
        raise AgentError("源码编码声明无效或与文件内容不符。") from exc
    except (OSError, RuntimeError, ValueError) as exc:
        raise AgentError("读取失败，请检查文件路径和访问权限。") from exc
    return {"path": path.relative_to(root).as_posix(), "encoding": encoding, "source": source}
