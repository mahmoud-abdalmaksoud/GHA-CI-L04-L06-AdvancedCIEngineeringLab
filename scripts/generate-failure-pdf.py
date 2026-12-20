import os
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

TRX_NS = {"trx": "http://microsoft.com/schemas/VisualStudio/TeamTest/2010"}


def collect_trx_data():
    files = sorted(Path("TestResults").rglob("*.trx"))
    suites = []
    failed_tests = []

    for file in files:
        root = ET.parse(file).getroot()
        counters = root.find(".//trx:ResultSummary/trx:Counters", TRX_NS)
        if counters is not None:
            total = int(counters.get("total", 0))
            passed = int(counters.get("passed", 0))
            failed = int(counters.get("failed", 0))
            suites.append((file.stem, total, passed, failed))

        for result in root.findall(
            ".//trx:Results/trx:UnitTestResult[@outcome='Failed']", TRX_NS
        ):
            name = result.get("testName", "Unknown")
            duration = result.get("duration", "")
            msg_el = result.find(".//trx:ErrorInfo/trx:Message", TRX_NS)
            stack_el = result.find(".//trx:ErrorInfo/trx:StackTrace", TRX_NS)
            message = (msg_el.text or "").strip() if msg_el is not None else ""
            stack = (stack_el.text or "").strip() if stack_el is not None else ""
            failed_tests.append(
                {
                    "suite": file.stem,
                    "name": name,
                    "duration": duration,
                    "message": message,
                    "stack": stack,
                }
            )

    return suites, failed_tests


def build_pdf(output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=1.5 * cm,
        rightMargin=1.5 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Title"],
        textColor=colors.HexColor("#b91c1c"),
        spaceAfter=10,
    )
    h2_style = ParagraphStyle(
        "H2Style",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#1f2937"),
        spaceBefore=12,
        spaceAfter=6,
    )
    mono_style = ParagraphStyle(
        "MonoStyle",
        parent=styles["Code"],
        fontName="Courier",
        fontSize=8,
        leading=10,
        backColor=colors.HexColor("#f3f4f6"),
        borderPadding=6,
    )

    story = []
    story.append(Paragraph("CI Pipeline Failure Report", title_style))

    repo = os.environ.get("GITHUB_REPOSITORY", "local")
    branch = os.environ.get("GITHUB_REF_NAME", "local")
    sha = os.environ.get("GITHUB_SHA", "unknown")[:12]
    run_id = os.environ.get("GITHUB_RUN_ID", "")
    server_url = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
    run_url = f"{server_url}/{repo}/actions/runs/{run_id}" if run_id else "N/A"
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    meta_data = [
        ["Repository", repo],
        ["Branch", branch],
        ["Commit SHA", sha],
        ["Run URL", run_url],
        ["Generated At", now],
    ]
    meta_table = Table(meta_data, colWidths=[4 * cm, 13.5 * cm])
    meta_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f3f4f6")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(meta_table)
    story.append(Spacer(1, 10))

    # Pipeline Steps Status
    story.append(Paragraph("Pipeline Step Outcomes", h2_style))
    step_rows = [
        ["Step", "Outcome"],
        ["Restore", os.environ.get("STEP_STATUS_RESTORE", "unknown")],
        ["Build", os.environ.get("STEP_STATUS_BUILD", "unknown")],
        ["Unit Tests", os.environ.get("STEP_STATUS_UNIT_TESTS", "unknown")],
        [
            "Integration Tests",
            os.environ.get("STEP_STATUS_INTEGRATION_TESTS", "unknown"),
        ],
    ]
    step_table = Table(step_rows, colWidths=[8.5 * cm, 9 * cm])
    step_style = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]
    for i, row in enumerate(step_rows[1:], start=1):
        if row[1] == "failure":
            step_style.append(
                ("BACKGROUND", (1, i), (1, i), colors.HexColor("#fee2e2"))
            )
            step_style.append(
                ("TEXTCOLOR", (1, i), (1, i), colors.HexColor("#b91c1c"))
            )
        elif row[1] == "success":
            step_style.append(
                ("BACKGROUND", (1, i), (1, i), colors.HexColor("#dcfce7"))
            )
            step_style.append(
                ("TEXTCOLOR", (1, i), (1, i), colors.HexColor("#166534"))
            )
    step_table.setStyle(TableStyle(step_style))
    story.append(step_table)

    # TRX Summary & Failed Tests
    suites, failed_tests = collect_trx_data()

    story.append(Paragraph("Test Suite Summary", h2_style))
    if suites:
        suite_rows = [["Test Suite", "Total", "Passed", "Failed"]]
        for name, total, passed, failed in suites:
            suite_rows.append([name, str(total), str(passed), str(failed)])
        suite_table = Table(
            suite_rows, colWidths=[8.5 * cm, 3 * cm, 3 * cm, 3 * cm]
        )
        suite_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        story.append(suite_table)
    else:
        story.append(
            Paragraph(
                "No TRX files were generated. The failure likely occurred during Restore or Build.",
                styles["Normal"],
            )
        )

    if failed_tests:
        story.append(Paragraph("Failed Test Details", h2_style))
        for idx, test in enumerate(failed_tests, start=1):
            story.append(
                Paragraph(
                    f"<b>{idx}. [{escape(test['suite'])}] {escape(test['name'])}</b>",
                    styles["Normal"],
                )
            )
            if test["duration"]:
                story.append(
                    Paragraph(
                        f"Duration: {escape(test['duration'])}", styles["Italic"]
                    )
                )
            if test["message"]:
                msg_html = escape(test["message"]).replace("\n", "<br/>")
                story.append(Paragraph(f"<b>Error Message:</b>", styles["Normal"]))
                story.append(Paragraph(msg_html, mono_style))
                story.append(Spacer(1, 4))
            if test["stack"]:
                stack_html = escape(test["stack"]).replace("\n", "<br/>")
                story.append(Paragraph(f"<b>Stack Trace:</b>", styles["Normal"]))
                story.append(Paragraph(stack_html, mono_style))
            story.append(Spacer(1, 10))

    doc.build(story)
    print(f"Generated failure report PDF: {output_path}")


if __name__ == "__main__":
    build_pdf(Path("TestResults/ci-failure-report.pdf"))
