import csv
import re
from pathlib import Path

import pytest


PATH_COVERAGE_TAG = re.compile(r"#\s*Path\s+\d+\b")


class TestReportPlugin:
    def __init__(self):
        self.results = {}

    def pytest_collection_finish(self, session):
        source_by_path = {}

        for item in session.items:
            test_path = Path(str(item.path))
            if test_path not in source_by_path:
                source_by_path[test_path] = test_path.read_text(
                    encoding="utf-8"
                ).splitlines()

            source_lines = source_by_path[test_path]
            line_number = item.location[1]
            source_line = source_lines[line_number]
            is_path_coverage = bool(PATH_COVERAGE_TAG.search(source_line))
            node_parts = item.nodeid.split("::")
            test_file = Path(node_parts[0]).name
            test_class = "::".join(node_parts[1:-1])
            test_name = node_parts[-1]

            self.results[item.nodeid] = {
                "test_file": test_file,
                "test_class": test_class,
                "test_name": test_name,
                "result": "NOT RUN",
                "path_coverage": "Path" if is_path_coverage else "Statement",
                "details": "",
            }

    def pytest_runtest_logreport(self, report):
        result = self.results[report.nodeid]

        if report.failed:
            result["result"] = "FAILED"
            result["details"] = str(report.longrepr)
        elif getattr(report, "wasxfail", None):
            result["result"] = "XPASS" if report.passed else "XFAIL"
            result["details"] = str(report.longrepr)
        elif report.skipped:
            result["result"] = "SKIPPED"
            result["details"] = str(report.longrepr)
        elif report.when == "call" and report.passed:
            result["result"] = "PASSED"


def run_tests(report_path=Path(__file__).with_name("test_report.csv")):
    plugin = TestReportPlugin()
    tests_path = Path(__file__).resolve().parent / "tests"
    exit_code = pytest.main(["-q", str(tests_path)], plugins=[plugin])

    with open(report_path, "w", newline="", encoding="utf-8") as report_file:
        columns = [
            "test_file",
            "test_class",
            "test_name",
            "result",
            "path_coverage",
            "details",
        ]
        writer = csv.DictWriter(report_file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(plugin.results.values())

    print("Test report saved to {}".format(report_path))
    return int(exit_code)


if __name__ == "__main__":
    raise SystemExit(run_tests())