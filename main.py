import argparse
import json
import sys
from pathlib import Path

from openai import OpenAI

from agent.controller import Controller
from config import ROOT, AgentError, Settings
from tools.file_reader import read_python
from tools.project_scanner import scan_project


def main() -> int:
    parser = argparse.ArgumentParser(description="DeepTest-Agent 项目分析与自动化测试")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (("scan", "扫描项目"), ("read", "读取源码"), ("analyze", "分析测试任务")):
        command = sub.add_parser(name, help=help_text)
        command.add_argument("--project", type=Path, default=ROOT / "workspace/demo_project")
        if name == "read":
            command.add_argument("file", help="项目内的相对路径")
        if name == "analyze":
            command.add_argument("task")
            command.add_argument("--file", help="随任务发送的源码相对路径")
    sub.add_parser("models", help="列出可用模型")
    testing = sub.add_parser("test", help="分析项目、生成测试并在隔离环境执行 Pytest")
    auto = sub.add_parser("auto-test", help="基于失败反馈迭代测试并记录实验")
    auto.add_argument("--project", type=Path, default=ROOT / "workspace/demo_project")
    auto.add_argument("--max-iterations", type=int, default=3)
    target = testing.add_mutually_exclusive_group()
    target.add_argument("--project", type=Path)
    target.add_argument("--replay", type=Path, help="使用已归档的源码和计划离线复验")
    sub.add_parser("api-check", help="验证 API 连通性与三种测试方法的 JSON 结构")
    args = parser.parse_args()
    try:
        if args.command == "auto-test":
            from agent.iteration_controller import run_auto
            result = run_auto(args.project, args.max_iterations)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if result["status"] == "completed" else 1
        elif args.command == "test":
            from agent.pipeline import run_project
            result = run_project(args.project or ROOT / "workspace/demo_project", replay=args.replay)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if result["status"] == "passed" else 1
        elif args.command == "scan":
            result = scan_project(args.project)
        elif args.command == "read":
            result = read_python(args.project, args.file)
        else:
            settings = Settings.load()
            with OpenAI(api_key=settings.api_key, base_url=settings.base_url,
                        timeout=30.0, max_retries=0) as client:
                controller = Controller(settings, client)
                if args.command == "models":
                    result = controller.models()
                elif args.command == "api-check":
                    result = controller.check_api()
                else:
                    result = controller.analyze(args.task, args.project, args.file)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except AgentError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
