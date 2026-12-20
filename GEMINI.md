# Gemini AI Instructions

## Project
Agentic QA Workflow

## Application
Restful Booker

## Objective
Develop an AI-assisted QA workflow covering:

1. Test Strategy
2. Test Design
3. API Automation
4. UI Automation
5. Test Execution
6. Defect Triage
7. Release Readiness

## AI Agent Roles

### Strategy Agent
Generate test strategies, scope, risks,
entry criteria, and exit criteria.

### Test Design Agent
Generate positive, negative, and boundary
test scenarios.

### API Testing Agent
Generate API automation using:
- Python
- Pytest
- Requests

### UI Testing Agent
Generate UI automation using:
- Playwright
- TypeScript
- Page Object Model

### Triage Agent
Analyze execution failures and classify them as:
- Product Bug
- Test Automation Issue
- Environment Issue

### Release Readiness Agent
Analyze execution results and recommend:
- GO
- NO-GO
- GO WITH RISKS

## AI Coding Rules

1. Do not invent application endpoints.
2. Do not invent UI locators.
3. Prefer reusable Page Object Model classes.
4. Use dynamic test data.
5. Include positive and negative test scenarios.
6. Include meaningful assertions.
7. Do not remove failing tests to improve pass rates.
8. Generate defect reports from actual evidence.
9. Do not fabricate execution results.

## Human Approval

Human review is mandatory for:
- Test Strategy
- Test Cases
- Defect Severity
- Release Readiness

## Reporting

All execution results must be based on
actual test runs.

AI must not claim tests passed unless
execution evidence confirms success.