"""在独立的 WASI 子进程中执行 Pytest 并归档原始结果。"""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys

from config import AgentError
from tools.result_parser import parse_result


def execute(work: Path, report: Path, names: list[str]) -> dict:
    if importlib.util.find_spec("wasi_python") is None:
        raise AgentError("隔离运行时不可用，已暂停执行。请安装依赖或人工审核归档。")
    here = Path(__file__).resolve().parent
    shutil.copyfile(here / "pytest_guest.py", work / "pytest_guest.py")
    (work / "pytest.ini").write_text("[pytest]\n", encoding="ascii")
    try:
        process = subprocess.run([sys.executable, "-I", str(here / "wasi_worker.py")], cwd=work,
                                 stdin=subprocess.DEVNULL, capture_output=True, timeout=180)
    except subprocess.TimeoutExpired as exc:
        (report / "stderr.log").write_text("隔离子进程启动或运行超时。", encoding="utf-8")
        raise AgentError("隔离子进程超时，已终止。") from exc
    if process.returncode:
        (report / "stderr.log").write_bytes(process.stderr)
        raise AgentError("WASI 隔离运行失败，已暂停，请审核归档 stderr.log。")
    raw = json.loads(process.stdout)
    (report / "stdout.log").write_text(raw["stdout"], encoding="utf-8")
    (report / "stderr.log").write_text(raw["stderr"], encoding="utf-8")
    metadata = {k: raw[k] for k in ("exit_code", "trap", "truncated")}
    (report / "process.json").write_text(json.dumps(metadata), encoding="utf-8")
    if raw["trap"] or raw["truncated"]:
        raise AgentError(f"来宾运行受限或输出不完整：{metadata}")
    return parse_result(raw["stdout"], raw["exit_code"], names)
