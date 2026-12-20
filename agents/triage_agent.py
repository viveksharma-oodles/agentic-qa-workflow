from pathlib import Path
from gemini_client import ask_gemini


ROOT = Path(__file__).resolve().parent.parent


def analyze_failures(failure_details):

    prompt_path = ROOT / "prompts" / "triage-agent.txt"

    instructions = prompt_path.read_text(
        encoding="utf-8"
    )

    prompt = f"""
{instructions}

Analyze the following real test execution failures:

{failure_details}

For each failure provide:

1. Test name
2. Suggested classification:
   - Product Bug
   - Test Automation Issue
   - Environment Issue
   - Insufficient Evidence
3. Possible root cause
4. Suggested severity
5. Investigation steps
6. Supporting evidence

Do not automatically classify failures as product bugs.
Do not invent missing execution evidence.
Clearly identify any assumptions.
"""

    return ask_gemini(prompt)