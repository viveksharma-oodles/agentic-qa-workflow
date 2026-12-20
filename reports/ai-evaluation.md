AI Evaluation Note
Project Overview
This project demonstrates an Agentic QA Workflow for the Restful Booker application. Multiple AI agents were used to generate test strategy, test cases, API automation, UI automation, defect triage, and release readiness recommendations.

Where the AI Agents Performed Well
Test Strategy Agent
Generated a structured test strategy document quickly.
Identified functional and validation testing areas.
Suggested realistic risks and test coverage.
Test Design Agent
Generated positive, negative, and boundary test scenarios.
Produced broad coverage of booking lifecycle workflows.
Reduced manual effort in test case creation.
API Automation Agent
Generated reusable pytest test structures.
Created CRUD and validation test scenarios.
Helped accelerate API test development.
Release Readiness Agent
Produced concise release summaries.
Highlighted risks and open issues.
Generated a Go / No-Go recommendation framework.
Where the AI Agents Were Incorrect
UI Automation Agent
Several generated Playwright locators did not match the actual application UI.

Examples:

First Name field locator could not be located during execution.
Some dynamic page elements required manual investigation.
Generated selectors assumed UI structures that did not exist.
Test Design Agent
A few generated test cases duplicated similar validation scenarios and required manual review for de-duplication.

API Automation Agent
Generated endpoint assumptions occasionally required validation against the actual API documentation.

How Issues Were Identified
Human review checkpoints were introduced during the workflow:

Stage	Human Validation
Test Strategy	Scope reviewed
Test Cases	Coverage reviewed
API Scripts	Endpoint verification
UI Scripts	Locator verification
Defect Reports	Severity validation
Release Decision	Final QA Lead approval
The UI locator issue was detected during Playwright execution when mandatory form fields could not be located successfully.

What Should Not Be Fully Trusted to AI

The following activities should continue to require human oversight:

Release approval decisions
Business-critical test coverage review
Locator validation for UI automation
Defect severity assignment
Production risk assessment
Root-cause analysis of failed tests
Lessons Learned

AI significantly accelerated test design and automation creation. However, generated automation artifacts required human validation before execution. The most common issues involved incorrect assumptions about UI structure and application behavior. A human QA Lead remains essential for governance, risk management, and final release approval.