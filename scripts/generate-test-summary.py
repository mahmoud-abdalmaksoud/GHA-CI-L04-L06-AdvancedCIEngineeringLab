import os
from pathlib import Path
import xml.etree.ElementTree as ET

namespace = {
    "trx": "http://microsoft.com/schemas/VisualStudio/TeamTest/2010"
}

files = sorted(Path("TestResults").rglob("*.trx"))

lines = [
    "## Automated Test Results",
    "",
    "| Test Suite | Total | Passed | Failed |",
    "|---|---:|---:|---:|"
]

total_tests = 0
total_passed = 0
total_failed = 0
failed_tests = []

for file in files:
    root = ET.parse(file).getroot()
    counters = root.find(
        ".//trx:ResultSummary/trx:Counters",
        namespace
    )

    if counters is None:
        raise ValueError(f"Missing test counters: {file}")

    total = int(counters.get("total", 0))
    passed = int(counters.get("passed", 0))
    failed = int(counters.get("failed", 0))

    total_tests += total
    total_passed += passed
    total_failed += failed

    lines.append(
        f"| {file.stem} | {total} | {passed} | {failed} |"
    )

    for result in root.findall(
        ".//trx:Results/trx:UnitTestResult[@outcome='Failed']",
        namespace
    ):
        test_name = result.get("testName", "Unknown")
        message_el = result.find(".//trx:ErrorInfo/trx:Message", namespace)
        message = (
            " ".join((message_el.text or "").split())
            if message_el is not None
            else ""
        )
        message = message.replace("|", "\\|")
        failed_tests.append((file.stem, test_name, message))

lines.append(
    f"| **Total** | **{total_tests}** | "
    f"**{total_passed}** | **{total_failed}** |"
)

if failed_tests:
    lines.extend([
        "",
        "### Failed Tests",
        "",
        "| Test Suite | Test Name | Message |",
        "|---|---|---|"
    ])
    for suite, name, message in failed_tests:
        lines.append(f"| {suite} | `{name}` | {message} |")

if not files:
    lines.append("\n**WARNING: No TRX files found.**")
elif total_failed > 0:
    lines.append("\n**Result: Tests failed.**")
elif total_tests > 0 and total_passed == total_tests:
    lines.append("\n**Result: All reported tests passed.**")
else:
    lines.append("\n**Result: Review incomplete or other test outcomes.**")

summary = "\n".join(lines) + "\n"

print(summary)

with open(
    os.environ["GITHUB_STEP_SUMMARY"],
    "a",
    encoding="utf-8"
) as output:
    output.write(summary)
