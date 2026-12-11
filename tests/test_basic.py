import json
import os
import sys
from pathlib import Path

import httpx
import pytest
from openai import OpenAI

from agent.controller import Controller, parse_object
from config import AgentError, Settings
from main import main
from tools.file_reader import MAX_BYTES, read_python
from tools.project_scanner import scan_project


def test_settings(tmp_path, monkeypatch):
    for name in ("DEEPSEEK_API_KEY", "DEEPSEEK_BASE_URL", "DEEPSEEK_MODEL"):
        monkeypatch.delenv(name, raising=False)
    env = tmp_path / ".env"
    with pytest.raises(AgentError, match="DEEPSEEK_API_KEY"):
        Settings.load(env)
    env.write_text("DEEPSEEK_API_KEY=fixture-key\nDEEPSEEK_BASE_URL=https://test.invalid\n"
                   "DEEPSEEK_MODEL=file-model", encoding="utf-8-sig")
    settings = Settings.load(env)
    assert (settings.api_key, settings.base_url, settings.model) == (
        "fixture-key", "https://test.invalid", "file-model")
    assert settings.api_key not in repr(settings)
    monkeypatch.setenv("DEEPSEEK_MODEL", "env-model")
    assert Settings.load(env).model == "env-model"


def test_scan(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src/a.py").touch()
    (tmp_path / "docs.txt").touch()
    for name in (".venv", ".git", "__pycache__"):
        (tmp_path / name).mkdir()
        (tmp_path / name / "hidden.py").touch()
    result = scan_project(tmp_path)
    assert result["directories"] == ["src"]
    assert result["python_files"] == ["src/a.py"]
    assert (result["file_count"], result["python_count"]) == (2, 1)


def test_source_encoding_and_limit(tmp_path):
    path = tmp_path / "demo.py"
    source = "# coding: gbk\nname = '测试'\n"
    path.write_bytes(source.encode("gbk"))
    assert read_python(tmp_path, path.name)["source"] == source
    path.write_bytes(bytes([255]))
    with pytest.raises(AgentError, match="编码"):
        read_python(tmp_path, path.name)
    path.write_bytes(b"x" * (MAX_BYTES + 1))
    with pytest.raises(AgentError, match="256 KiB"):
        read_python(tmp_path, path.name)


def test_path_bounds(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    outside = tmp_path / "private.py"
    outside.touch()
    for path in ("../private.py", str(outside)):
        with pytest.raises(AgentError, match="相对"):
            read_python(root, path)
    (root / "notes.txt").touch()
    with pytest.raises(AgentError, match="普通 Python"):
        read_python(root, "notes.txt")


@pytest.mark.parametrize("content", ["[1, 2]", "not json"])
def test_reject_invalid_json(content):
    with pytest.raises(AgentError, match="JSON"):
        parse_object(content)


def fake_client(handler):
    # 内存传输仍经过真实 SDK 的请求构造与响应解析，全程离线。
    return OpenAI(api_key="fixture", base_url="https://test.invalid", max_retries=0,
                  http_client=httpx.Client(transport=httpx.MockTransport(handler)))


def completion(value: dict) -> httpx.Response:
    return httpx.Response(200, json={"id": "fixture", "model": "test", "created": 0,
        "object": "chat.completion", "choices": [{"index": 0, "finish_reason": "stop",
        "message": {"role": "assistant", "content": json.dumps(value)}}]})


def test_check_and_analysis(tmp_path: Path):
    methods = [{"name": str(i), "description": "离线示例"} for i in range(3)]
    calls = []

    def handle(req):
        calls.append(json.loads(req.content))
        return completion({"methods": methods} if len(calls) == 1 else {"analysis": "检查空输入"})

    (tmp_path / "demo.py").write_text("value = 1", encoding="utf-8")
    with fake_client(handle) as client:
        agent = Controller(Settings("fixture", "https://test.invalid", "test"), client)
        assert agent.check_api() == {"methods": methods}
        assert agent.analyze("分析", tmp_path, "demo.py")["analysis"] == "检查空输入"
    assert calls[0]["model"] == "test"
    assert calls[0]["response_format"] == {"type": "json_object"}
    messages = calls[1]["messages"]
    assert [m["role"] for m in messages] == ["system", "user", "assistant", "user"]
    assert "value = 1" in messages[-1]["content"]


def test_reject_wrong_schema():
    with fake_client(lambda req: completion({"methods": []})) as client:
        agent = Controller(Settings("fixture", "https://test.invalid", "test"), client)
        with pytest.raises(AgentError, match="三种"):
            agent.check_api()
        assert len(agent.messages) == 1


def test_discover_when_model_missing():
    paths = []

    def handle(req):
        paths.append(req.url.path)
        return httpx.Response(200, json={"object": "list", "data": [
            {"id": "listed-model", "object": "model", "created": 0, "owned_by": "fixture"}]})

    with fake_client(handle) as client:
        agent = Controller(Settings("fixture", "https://test.invalid", ""), client)
        with pytest.raises(AgentError, match="DEEPSEEK_MODEL.*listed-model"):
            agent.check_api()
    assert paths == ["/models"]


def test_api_error_redaction():
    with fake_client(lambda req: httpx.Response(401, json={"error": "secret-value"})) as client:
        agent = Controller(Settings("fixture", "https://test.invalid", "test"), client)
        with pytest.raises(AgentError, match="401") as failure:
            agent.check_api()
        assert "secret-value" not in str(failure.value)


def test_directory_link_cannot_escape(tmp_path):
    root = tmp_path / "project"
    outside = tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    (outside / "demo.py").touch()
    link = root / "linked"
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(str(outside), str(link))
    else:
        link.symlink_to(outside, target_is_directory=True)
    assert scan_project(root)["directories"] == []
    with pytest.raises(AgentError, match="之外"):
        read_python(root, "linked/demo.py")


def test_demo_cli(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["main.py", "scan"])
    assert main() == 0
    assert json.loads(capsys.readouterr().out)["python_files"] == ["example.py"]
    monkeypatch.setattr(sys, "argv", ["main.py", "read", "example.py"])
    assert main() == 0
    assert "def mean(" in json.loads(capsys.readouterr().out)["source"]
