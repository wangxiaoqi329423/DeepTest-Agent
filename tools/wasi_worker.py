"""隔离子进程入口；只向来宾授予工作副本和 Pytest 依赖的读权限。"""
import json
from importlib.metadata import distribution
from pathlib import Path
import sys
import tempfile
import zipfile

from wasi_python import Grant, run


def main() -> None:
    work = Path.cwd()
    with tempfile.TemporaryDirectory() as temp:
        deps = Path(temp)
        # 只打包测试框架需要的纯 Python 文件，避免暴露宿主 site-packages。
        with zipfile.ZipFile(deps / "pytest.zip", "w") as bundle:
            for name in ("pytest", "pluggy", "packaging", "iniconfig", "pygments"):
                dist = distribution(name)
                for file in dist.files or []:
                    if ".." not in file.parts and file.suffix == ".py":
                        bundle.write(dist.locate_file(file), str(file))
                    elif file.name == "METADATA" and file.parent.suffix == ".dist-info":
                        bundle.write(dist.locate_file(file), str(file))
        result = run(["/work/pytest_guest.py"], grants=[Grant(work, "/work"), Grant(deps, "/deps")],
                     import_path=["/deps/pytest.zip"], env={"PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"},
                     deadline_s=30, memory_bytes=512 * 1024**2, output_bytes=2 * 1024**2,
                     cache_dir=False)
    sys.stdout.write(json.dumps({"stdout": result.stdout.decode("utf-8", "replace"),
                                 "stderr": result.stderr.decode("utf-8", "replace"),
                                 "exit_code": result.exit_code, "trap": result.trapped,
                                 "truncated": list(result.truncated)}))


if __name__ == "__main__":
    main()
