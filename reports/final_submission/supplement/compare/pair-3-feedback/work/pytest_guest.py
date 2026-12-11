"""此入口仅由 WASI 中的解释器执行。"""
import json
import os
import sys
import time

import pytest


class Events:
    def __init__(self):
        self.items = []
        self.reports = []

    def pytest_collection_finish(self, session):
        self.items = [item.nodeid for item in session.items]

    def pytest_collectreport(self, report):
        if report.failed:
            self.reports.append([report.nodeid, "collect", "failed", str(report.longrepr)])

    def pytest_runtest_logreport(self, report):
        self.reports.append([report.nodeid, report.when, report.outcome,
                             str(report.longrepr) if report.failed else ""])


if __name__ == "__main__":
    os.chdir("/work")
    sys.path.extend(["/work/source/src", "/work/source"])
    events = Events()
    start = time.monotonic()
    code = pytest.main(["-q", "--color=no", "--capture=sys", "--noconftest", "-p", "no:cacheprovider",
                        "-p", "no:faulthandler", "-p", "no:logging", "--import-mode=importlib", "-c", "/work/pytest.ini",
                        "/work/generated/test_generated.py"], plugins=[events])
    summary = {"items": events.items, "reports": events.reports, "seconds": time.monotonic() - start}
    print("\nDEEPTEST_EVENTS=" + json.dumps(summary))
    sys.exit(int(code))
