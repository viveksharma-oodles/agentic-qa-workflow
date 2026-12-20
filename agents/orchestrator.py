import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET

from datetime import datetime, timezone
from pathlib import Path

from triage_agent import analyze_failures
from gemini_client import ask_gemini


ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
RUNS = REPORTS / "runs"

REPORTS.mkdir(exist_ok=True)
RUNS.mkdir(exist_ok=True)


def summarize_junit(path):
    """
    Read real JUnit XML results.
    Works with both testsuite and testsuites roots.
    """

    empty = {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "skipped": 0,
    }

    if not path.exists():
        raise RuntimeError(f"Missing result file: {path}")

    tree = ET.parse(path)
    root = tree.getroot()

    cases = root.findall(".//testcase")

    if root.tag == "testcase":
        cases = [root]

    failed = 0
    skipped = 0

    failures = []

    for case in cases:


        # ElementTree elements can be falsey, so check explicitly.
        failure = case.find("failure")

        if failure is None:
            failure = case.find("error")

        if failure is not None:
            failed += 1

            failures.append({
                "test": case.attrib.get("name"),
                "message": failure.attrib.get(
                    "message", ""
                ),
                "details": (failure.text or "")[:3000],
            })

        elif case.find("skipped") is not None:
            skipped += 1

    total = len(cases)

    return (
        {
            "total": total,
            "passed": total - failed - skipped,
            "failed": failed,
            "skipped": skipped,
        },
        failures
    )


def execute_tests():

    api_xml = REPORTS / "api-results.xml"
    ui_xml = REPORTS / "ui-results.xml"

    for path in (api_xml, ui_xml):
        path.unlink(missing_ok=True)

    print("\nExecuting API tests...")

    subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "api_tests",
            "-v",
            f"--junitxml={api_xml}"
        ],
        cwd=ROOT,
        check=False
    )

    print("\nExecuting UI tests...")

    env = os.environ.copy()
    env["PLAYWRIGHT_JUNIT_OUTPUT_NAME"] = str(ui_xml)

    subprocess.run(
        [
            "npx.cmd" if os.name == "nt" else "npx",
            "playwright",
            "test",
            "--reporter=junit"
        ],
        cwd=ROOT,
        env=env,
        check=False
    )

    api, api_failures = summarize_junit(api_xml)
    ui, ui_failures = summarize_junit(ui_xml)

    return api, ui, api_failures + ui_failures


def main():

    print("\nAGENTIC QA WORKFLOW")

    approval = input(
        "\nQA Lead: Approve test execution? (yes/no): "
    )

    if approval.strip().lower() != "yes":
        print("Execution not approved.")
        return

    api, ui, failures = execute_tests()

    run_id = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    result = {
        "run_id": run_id,
        "api": api,
        "ui": ui,
        "failures": failures,
    }

    run_file = RUNS / f"{run_id}.json"

    run_file.write_text(
        json.dumps(result, indent=2),
        encoding="utf-8"
    )

    print("\nExecution recorded:", run_file)

    print("\nAPI:", api)
    print("UI:", ui)

    if failures:
        print("\nRunning Gemini Triage Agent...")

        try:
            triage = analyze_failures(
                json.dumps(failures, indent=2)
            )

            triage_path = (
                REPORTS / f"triage-{run_id}.md"
            )

            triage_path.write_text(
                triage,
                encoding="utf-8"
            )

            print("\nGemini Triage Recommendation:")
            print(triage)

        except Exception as exc:
            print("AI triage unavailable:", exc)

    total = api["total"] + ui["total"]
    failed = api["failed"] + ui["failed"]

    if total == 0:
        recommendation = "NO-GO"
        reason = "No tests were executed."
    elif failed > 0:
        recommendation = "NO-GO"
        reason = "One or more tests failed; investigation required."
    else:
        recommendation = "GO WITH RISKS"
        reason = (
            "Executed tests passed, but coverage and "
            "open defects still require QA Lead review."
        )

    print("\nRunning Release Readiness Agent...")

    try:
        release_prompt = (
            ROOT / "prompts" / "release-agent.txt"
        ).read_text(encoding="utf-8")

        ai_recommendation = ask_gemini(
            f"""
{release_prompt}

Actual execution results:

{json.dumps(result, indent=2)}

Conservative rule-based recommendation:
{recommendation}

Reason:
{reason}

Generate an evidence-based release risk assessment.

Do not invent test coverage or defect status.
Do not automatically approve production release.
"""
        )

        release_path = REPORTS / f"release-{run_id}.md"
        release_path.write_text(
            ai_recommendation,
            encoding="utf-8"
        )

        print("\nGemini Recommendation:")
        print(ai_recommendation)

    except Exception as exc:
        print("AI release analysis unavailable:", exc)

    print("\nQA LEAD APPROVAL")

    print("Suggested verdict:", recommendation)

    verdict = input(
        "Enter GO / NO-GO / GO WITH RISKS "
        "(or leave blank to withhold approval): "
    ).strip().upper()

    valid = {"GO", "NO-GO", "GO WITH RISKS"}

    if verdict not in valid:
        print("No final verdict approved.")
        return

    reviewer = input("Reviewer name: ").strip()

    if not reviewer:
        print("Reviewer name required. Approval not saved.")
        return

    reason_text = input(
        "Enter your release decision reasoning: "
    ).strip()

    if not reason_text:
        print("Reason required. Approval not saved.")
        return

    approval_data = {
        "run_id": run_id,
        "verdict": verdict,
        "reviewer": reviewer,
        "reason": reason_text,
        "approved_at": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    approval_file = REPORTS / "release-approval.json"

    approval_file.write_text(
        json.dumps(approval_data, indent=2),
        encoding="utf-8"
    )

    print("\nRelease decision saved.")
    print("QA workflow completed.")


if __name__ == "__main__":
    main()