import json
from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "reports" / "runs"

st.set_page_config(
    page_title="Agentic QA Dashboard",
    layout="wide"
)

st.title("Agentic QA Dashboard")

st.caption("Restful Booker | Gemini + Pytest + Playwright")

run_files = sorted(RUNS.glob("*.json")) if RUNS.exists() else []

runs = []

for file in run_files:
    try:
        data = json.loads(file.read_text(encoding="utf-8"))
        runs.append(data)
    except (OSError, ValueError):
        st.warning(f"Could not read {file.name}")

if not runs:
    st.warning(
        "No execution data found. Run the QA orchestrator first."
    )
    st.stop()

latest = runs[-1]

api = latest["api"]
ui = latest["ui"]

total = api["total"] + ui["total"]
passed = api["passed"] + ui["passed"]
failed = api["failed"] + ui["failed"]
skipped = api["skipped"] + ui["skipped"]

st.subheader("Latest Execution Summary")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Tests", total)
col2.metric("Passed", passed)
col3.metric("Failed", failed)
col4.metric("Skipped", skipped)

st.subheader("Suite Results")

suite_df = pd.DataFrame([
    {"Suite": "API", **api},
    {"Suite": "UI", **ui}
])

st.dataframe(suite_df, hide_index=True)

st.subheader("Execution Trend")

trend = pd.DataFrame([
    {
        "Run": r["run_id"],
        "Passed": r["api"]["passed"] + r["ui"]["passed"],
        "Failed": r["api"]["failed"] + r["ui"]["failed"]
    }
    for r in runs
])

st.line_chart(trend.set_index("Run")[["Passed", "Failed"]])

st.subheader("Release Readiness")

approval_file = (
    ROOT / "reports" / "release-approval.json"
)

if approval_file.exists():
    approved = json.loads(
        approval_file.read_text(encoding="utf-8")
    )

    if approved.get("run_id") == latest["run_id"]:
        st.success(
            f"QA Lead Decision: {approved['verdict']}"
        )
        st.write(approved.get("reason", ""))
    else:
        st.warning("Latest run requires QA Lead review.")
else:
    st.warning("No approved release verdict available.")

st.subheader("Defects")

defect_files = sorted(
    (ROOT / "defects").glob("DEFECT-*.md")
)

for defect in defect_files:
    st.markdown(f"**{defect.name}**")
    st.caption(str(defect.relative_to(ROOT)))
    
    with st.expander("View Report"):
        st.markdown(
            defect.read_text(encoding="utf-8")
        )