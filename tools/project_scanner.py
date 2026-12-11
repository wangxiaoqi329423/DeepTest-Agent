import os
from pathlib import Path

from config import AgentError

EXCLUDED = {".venv", "venv", "__pycache__", ".git", ".pytest_cache", ".mypy_cache",
            ".ruff_cache", "node_modules", "build", "dist", "htmlcov"}


def project_root(directory: Path) -> Path:
    root = directory.resolve(strict=True)
    if not root.is_dir():
        raise AgentError("项目路径必须是目录。")
    return root


def scan_project(directory: Path) -> dict:
    files: list[str] = []
    directories: list[str] = []

    def report_error(error: OSError) -> None:
        raise error

    try:
        root = project_root(directory)
        for current, dirs, names in os.walk(root, onerror=report_error):
            parent = Path(current)
            # 原地裁剪遍历，跳过符号链接与 Windows 目录联接。
            dirs[:] = sorted(d for d in dirs if d.lower() not in EXCLUDED
                             and not (parent / d).is_symlink() and (parent / d).resolve() == parent / d)
            directories.extend((parent / d).relative_to(root).as_posix() for d in dirs)
            for name in sorted(names):
                path = parent / name
                if not path.is_symlink() and path.is_file():
                    files.append(path.relative_to(root).as_posix())
    except (OSError, RuntimeError) as exc:
        raise AgentError("扫描失败，请检查项目目录和访问权限。") from exc
    python_files = [f for f in files if f.lower().endswith(".py")]
    return {"project": root.name, "directories": directories, "files": files,
            "python_files": python_files, "file_count": len(files), "python_count": len(python_files)}
