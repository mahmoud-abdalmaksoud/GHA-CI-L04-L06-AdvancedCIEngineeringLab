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

lines.append(
    f"| **Total** | **{total_tests}** | "
    f"**{total_passed}** | **{total_failed}** |"
)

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
