# AI-Assisted Anonymous Patient and Family Feedback Integration for Hospital Quality Management

## Project Information

- Author: Isata Dionne Koroma
- Programme: AI Consulting & Integration
- Institution: Ironhack
- Week: 3
- Project 1: System Contracts and AI Integration
- Project period: 14–18 December 2026
- Project status: In development

## 1. Project Overview

This project develops a small AI-assisted integration between two systems to support hospital quality management through the structured processing of anonymous patient and family feedback.

The project combines deterministic Python processing of quantitative satisfaction ratings with a direct Large Language Model (LLM) transformation of qualitative feedback comments.

The integration validates incoming questionnaire data, transforms qualitative feedback into standardized topic classifications, sentiment analysis results and concise summaries, and transmits the validated output to a simulated Hospital Quality Management System through a REST API.

The primary focus is on system contracts, reliable data exchange, data integrity, validation, traceability and controlled AI integration.

The project uses exclusively synthetic data and does not access real patient information or hospital information systems.

This project is a healthcare-specific adaptation of Ironhack's suggested use case: Customer Feedback to a Reporting System.

## 2. Business Problem

Hospitals collect patient and family feedback to evaluate patient satisfaction, healthcare service quality and patient experience.

In traditional paper-based feedback systems, patients and family members may complete anonymous questionnaires and deposit them in designated feedback collection boxes during hospitalization or after discharge.

These questionnaires may contain both quantitative satisfaction ratings and qualitative feedback comments.

Manual processing of this feedback can present several challenges:

- Time-consuming review and classification of qualitative feedback.
- Inconsistent categorization of patient and family experiences.
- Delayed identification of recurring complaints and quality concerns.
- Difficulty combining quantitative and qualitative feedback.
- Limited standardization of feedback records across departments.
- Difficulties maintaining traceability between original feedback and processed results.

These challenges may reduce the efficiency of feedback analysis and quality improvement activities.

## 3. Project Objectives

The objective of this project is to demonstrate how a controlled AI integration can support the structured processing of anonymous patient and family feedback.

The specific objectives are:

- Standardize incoming feedback records using predefined JSON contracts.
- Validate quantitative satisfaction ratings using deterministic Python code.
- Transform qualitative feedback into standardized topic categories, sentiment values and concise summaries using an LLM.
- Preserve original questionnaire data and maintain data integrity.
- Ensure traceability between source questionnaires and destination records.
- Prevent invalid and duplicate records from reaching the destination system.
- Demonstrate reliable data exchange through a REST API.
- Support human review and hospital quality improvement activities.
- Demonstrate responsible AI integration using exclusively synthetic data.

The integration supports hospital quality management personnel but does not replace human judgement, clinical expertise or professional decision-making.

## 4. Measurable Success Criteria

The project will be evaluated against the following measurable success criteria.

| ID    | Success Criterion               | Measurement or Acceptance Target                                                                                                           |
| ----- | ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| SC-01 | Valid input processing          | At least one valid synthetic questionnaire completes the end-to-end workflow successfully.                                                 |
| SC-02 | Input validation                | All tested invalid input records are rejected before the LLM is called.                                                                    |
| SC-03 | Quantitative data integrity     | 100% of original satisfaction ratings remain unchanged in successfully processed records.                                                  |
| SC-04 | Controlled LLM transformation   | One defined LLM transformation produces topic, sentiment and summary for each successfully processed non-empty feedback comment.           |
| SC-05 | Category consistency            | 100% of accepted topic and sentiment values comply with the predefined allowed categories.                                                 |
| SC-06 | Factual accuracy                | All summaries in the demonstration test set preserve the source meaning without unsupported information, as assessed through human review. |
| SC-07 | Output validation               | 100% of records transmitted to the destination system pass deterministic output validation.                                                |
| SC-08 | API integration                 | At least one valid output record receives a successful HTTP 201 response from the simulated destination API.                               |
| SC-09 | Duplicate prevention            | Repeated submission of the same source_id creates no additional destination record.                                                        |
| SC-10 | Failure handling                | All six mandatory failure scenarios are tested and handled with clear error messages.                                                      |
| SC-11 | Source traceability             | 100% of successfully delivered records retain their original source_id.                                                                    |
| SC-12 | Missing qualitative information | Empty or whitespace-only feedback comments are processed using the deterministic fallback without an LLM API call.                         |
| SC-13 | Data protection                 | Zero real patient records, exposed API credentials or personally identifiable information are used in project evidence.                    |
| SC-14 | Reproducibility                 | Another student can install, configure, run and test the integration using the repository documentation.                                   |

### Mandatory Failure Scenarios

The following six failure scenarios must be tested:

1. Missing required input field.
2. Invalid input type.
3. LLM response that is not valid JSON.
4. LLM response with a missing required field.
5. Destination API failure.
6. Duplicate source record.

### Acceptance Conditions

The project is considered technically successful when:

- The complete happy path runs successfully.
- All six mandatory failure scenarios are handled safely.
- Invalid records do not reach the destination system.
- Original questionnaire data remains unchanged.
- Actual generated results and failure evidence are documented.
- The integration can be reproduced using the repository documentation.

These criteria represent planned acceptance targets. Achievement must be verified through implementation, testing and documented evidence.

## 5. Scope Limits

The project is intentionally limited to a small, reliable and reproducible AI integration between two systems.

### 5.1 In Scope

- One real-world healthcare business problem.
- One source system containing digitized anonymous feedback questionnaires in JSON format.
- One simulated Hospital Quality Management System as the destination.
- Synthetic quantitative and qualitative feedback data.
- Deterministic Python processing.
- Input validation.
- One direct LLM transformation for topic classification, sentiment analysis and summarization.
- Predefined topic and sentiment categories.
- Deterministic fallback for empty qualitative feedback.
- Output assembly and validation.
- REST API communication using HTTP POST.
- API authentication through environment variables.
- Limited retries for temporary API failures.
- Duplicate detection and prevention.
- Source traceability and data integrity.
- Error handling and logging.
- Testing of the happy path and all six mandatory failure scenarios.
- Documentation of system contracts and coding agent instructions.
- Reproducible repository setup and execution.
- Final project presentation and demonstration.

### 5.2 Out of Scope

The following technologies, functionalities and activities are excluded:

- Autonomous AI agents and agent-based application architectures.
- Multi-agent systems.
- Model Context Protocol (MCP).
- Retrieval-Augmented Generation (RAG).
- Multi-tenant application architecture.
- Additional source or destination systems.
- Real patient data and personally identifiable information.
- Integration with actual hospital information systems or electronic health records.
- Optical Character Recognition (OCR).
- Scanning and automated digitization of paper questionnaires.
- Automated handwriting recognition.
- Audio transcription and speech-to-text integration.
- Clinical diagnosis and medical recommendations.
- Automated clinical decision-making.
- Graphical user interfaces.
- Gradio or Streamlit applications.
- Interactive dashboards.
- Mobile applications.
- Automated email notifications.
- Production cloud deployment.
- Complex database infrastructure.
- LLM training and fine-tuning.

### 5.3 Scope Control

The project must remain focused on the required integration workflow.

Additional technologies or functionalities must not be introduced before the mandatory integration path works successfully.

Codex may assist with software development under the instructions defined in agents.md, but it must not become an autonomous component of the application.

All implementation decisions must comply with the system contracts defined in contracts.md.

Reliability, validation, data integrity, traceability and reproducibility take priority over additional features.

The project represents an educational prototype and is not intended for direct clinical or production use.

## 6. System Flow

### 6.1 System Architecture

The integration follows a controlled, sequential workflow connecting one source system to one destination system.

Deterministic Python code controls the workflow. The LLM performs only the defined qualitative feedback transformation.

```mermaid
flowchart TD
    A["Anonymous Paper Questionnaires"] --> B["Digitization - Outside Project Scope"]
    B --> C["System A: Synthetic JSON Input"]
    C --> D["Python: Input Validation"]
    D -->|Invalid| E["Reject Record and Log Error"]
    D -->|Valid| F["Python: Field Selection"]
    F --> G["Preserve Quantitative Data and Metadata"]
    F --> H{"Non-empty Feedback Comment?"}
    H -->|Yes| I["Direct LLM Transformation"]
    H -->|No| J["Deterministic Fallback"]
    I --> K["Transformation Validation"]
    J --> K
    K -->|Invalid| E
    K -->|Valid| L["Python: Output Assembly"]
    G --> L
    L --> M["Final Output Validation"]
    M -->|Invalid| E
    M -->|Valid| N["REST API: POST /api/feedback"]
    N --> O["System B: Simulated Hospital Quality Management System"]
    O --> P{"API Response"}
    P -->|201 Created| Q["Successful Delivery and Evidence"]
    P -->|409 Duplicate| R["Duplicate Handling and Logging"]
    P -->|Temporary Failure| S["Limited Retries with Duplicate Protection"]
    S -->|Retry permitted| N
    S -->|Retries exhausted| T["Report API Failure and Log Error"]
    P -->|Permanent Failure| T
```

### 6.2 Workflow Description

1. Receive synthetic JSON feedback from the source system.
2. Validate required fields, data types and allowed values.
3. Reject invalid input before further processing.
4. Separate quantitative data and questionnaire metadata from qualitative feedback.
5. Send only non-empty qualitative feedback to the LLM.
6. Perform topic classification, sentiment analysis and summarization.
7. Use a deterministic fallback when qualitative feedback is empty.
8. Validate the qualitative transformation result.
9. Combine the original questionnaire data with the validated transformation.
10. Validate the complete output record.
11. Transmit the validated record to the destination system through a REST API.
12. Handle API responses, temporary failures and duplicate records.
13. Record request, response, processing outcomes and destination evidence.

The LLM does not control validation, routing, authentication, API communication or the overall integration workflow.

## 7. Trust Boundaries

The integration establishes explicit trust boundaries to ensure controlled data exchange, data integrity, security and reliable AI processing.

Data received from external sources or generated by the LLM must not be trusted automatically.

### TB-01: Source System to Python Integration

Incoming JSON questionnaire data is treated as untrusted until validated.

Security and validation controls:

- Validate all required fields.
- Validate data types and allowed values.
- Validate satisfaction rating ranges.
- Validate submission dates.
- Reject invalid or incomplete records.
- Check for duplicate source identifiers.
- Prevent invalid input from reaching the LLM or destination system.

### TB-02: Python Integration to LLM API

Only the validated qualitative feedback_comment field is transmitted to the LLM together with predefined transformation instructions.

Security and validation controls:

- Apply data minimization.
- Use exclusively synthetic feedback.
- Exclude questionnaire identifiers, metadata and quantitative ratings.
- Treat feedback comments as data, not instructions.
- Store LLM API credentials in environment variables.
- Restrict the LLM to one defined transformation.

### TB-03: LLM Response to Python Integration

The LLM response is treated as untrusted generated data.

Security and validation controls:

- Validate JSON structure.
- Validate required fields and data types.
- Enforce predefined topic and sentiment categories.
- Reject unexpected fields.
- Reject malformed or incomplete responses.
- Assess factual consistency through testing and human review.
- Prevent invalid LLM results from reaching the destination system.

### TB-04: Python Integration to Destination API

Only fully validated output records may cross this boundary.

Security and validation controls:

- Validate the complete output record.
- Verify original source data integrity.
- Preserve the original source_id.
- Authenticate API requests.
- Prevent duplicate destination records.
- Use limited retries for temporary API failures.
- Prevent unauthorized or invalid data transmission.

### TB-05: Destination API Response to Python Integration

Destination API responses must be verified before successful delivery is reported.

Security and validation controls:

- Check HTTP response status codes.
- Validate the expected response structure.
- Verify the association with the original source record.
- Handle authentication failures and duplicate responses.
- Handle temporary and permanent API failures.
- Record successful and unsuccessful delivery outcomes.

### TB-06: Integration to Evidence and Logging

Processing evidence and logs must be handled securely.

Security and validation controls:

- Record processing outcomes and timestamps.
- Maintain source traceability.
- Record clear error messages.
- Never expose API keys or authentication credentials.
- Store only synthetic project data.
- Preserve sufficient evidence for verification and reproducibility.

### Trust Boundary Principles

- Never trust external input automatically.
- Never trust LLM-generated output automatically.
- Validate data before crossing system boundaries.
- Keep workflow control within deterministic Python code.
- Apply data minimization and separation of responsibilities.
- Preserve original questionnaire data.
- Protect authentication credentials.
- Reject invalid data before destination delivery.
- Maintain traceability throughout the integration.

## 8. Day 2 destination mock

Use synthetic questionnaires only. In the hospital-feedback environment, set
`DESTINATION_API_KEY` in the server and client environments to the same
local test secret. Set `DESTINATION_API_URL` in the client environment to
`http://127.0.0.1:8000/api/feedback`. These modules read process variables
only. Run from the project root with one worker.

```bash
python -m uvicorn src.mock_api:create_app --factory --host 127.0.0.1 --port 8000
```

- `src/mock_api.py` authenticates POST requests using X-API-Key and stores
  records by source_id in memory. Restarting clears all records. For controlled
  tests, create_app(temporary_failures=2) returns 503 for the first two
  valid new submissions. No public request can enable this setting.
- `src/output_validation.py` checks questionnaire fields, categories, summary
  and method consistency on both sides. Factual review and transformation
  provenance belong to the later transformation stage.
- `src/integration.py` exposes send_feedback(source, record). Supply an independent
  original questionnaire and a complete output. The client accepts only local
  HTTP endpoints and retries transport failures and valid 500/503 receipts
  twice with 0.1 and 0.2 second delays. HTTP 409 remains an unconfirmed
  delivery even after a timeout. Each JSON receipt contains status and
  source_id (null for 400 and 401). Only a matching 201 created confirms success.
- `tests/test_destination.py` uses generated credentials and illustrative
  output fixtures. Run the suite with `python -m pytest tests/ -q`.
  Add `--log-cli-level=INFO` to see timestamped client evidence.

On 15 December 2026 the Conda suite passed all 58 tests. In-process HTTP
tests confirmed creation of FB-001 (201), duplicate rejection (409), invalid
records (400), authentication failure (401), recovery after two 503 responses
and failure after three. Losing the first creation response and retrying
left one stored record. No LLM was called.

A separate loopback Uvicorn run for FB-001 returned 503, then 201 on retry
and 409 on resubmission. The server held exactly one record.

## 9. Day 2 verification

All four Ironhack Day 2 requirements were met on 15 December 2026.

| Master Guide requirement | Verification |
| --- | --- |
| 1. Create the repository and environment setup | Git confirmed a working tree. The hospital-feedback environment ran Python 3.11.13 and pip check found no broken requirements. |
| 2. Implement source loading and input validation | 38 tests covered UTF-8 loading, strict questionnaire validation, rejection and preservation of source data. |
| 3. Implement the destination API client or a safe mock | Both the client and FastAPI mock are implemented. 20 tests covered delivery, validation, authentication, duplicates and failure handling. |
| 4. Test both system connections without the LLM | The verification loaded the local JSON examples and sent FB-001 through the client to the in-process mock. The mock stored one record across three requests. |

### Repository map

| Path | Responsibility |
| --- | --- |
| `README.md`, `agents.md`, `contracts.md` | Project guide, development rules and authoritative system contracts |
| `requirements.txt`, `.env.example`, `.gitignore` | Dependencies, configuration template and local file exclusions |
| `src/input_validation.py` | Load and validate source questionnaires |
| `src/output_validation.py` | Check destination records and transformation consistency |
| `src/integration.py` | Compare the record with its source, deliver it and verify receipts |
| `src/mock_api.py` | Authenticate requests and store synthetic feedback |
| `examples/input_valid.json`, `examples/input_invalid.json` | Synthetic source fixtures from the input contract |
| `tests/test_input_validation.py`, `tests/test_destination.py` | Source and destination tests |
| `evidence/day2_test_results.txt`, `evidence/day2_api_evidence.json` | Captured test output and sanitized HTTP exchanges |

### Reproduce the checks

Run from the repository root. For a new environment, first run
`conda create -n hospital-feedback python=3.11.13`. Then run the following.

```bash
conda activate hospital-feedback
python -m pip install -r requirements.txt
python -m pip check
python -m pytest tests/ -v
```

The tests supply temporary credentials and use an in-process FastAPI client.
No running server, private configuration file or LLM key is needed.
To inspect the two connections separately, run these commands.

```bash
python -m pytest tests/test_input_validation.py -v
python -m pytest tests/test_destination.py -v --log-cli-level=INFO
```

### Evidence and tested failures

The [verbose test transcript](evidence/day2_test_results.txt) records 58 passes
in 2.46 seconds. The [API capture](evidence/day2_api_evidence.json) records
a separate in-process run with one simulated failure. Each exchange includes
the timestamp, method, path, media type, synthetic body, HTTP code and JSON
receipt. Authentication headers were omitted. The request's `llm` method
label belongs to a hand-written test fixture. No model generated the content.

| Required failure scenario | Observed behaviour |
| --- | --- |
| 1. Missing required input field | The invalid example lacked source_id and failed validation. |
| 2. Invalid input type | The same example contained a string nursing_care rating. The validator also flagged waiting_time above 5. |
| 5. Destination API failure | The capture shows 503 followed by 201 on retry. Separate tests verified recovery after two failures and stopping after three. |
| 6. Duplicate source record | Resubmitting FB-001 returned 409. A separate lost-response test also left exactly one stored record. |

Tests also covered malformed files, invalid dates and ratings, altered source
data, missing client configuration, HTTP 400 and 401, malformed receipts and
a mismatched response identifier. Client validation stopped invalid submissions
before transmission. Direct mock tests exercised server-side rejection.

### Limits of Day 2 verification

Duplicate protection lasts for one mock process. Historical checks before
transformation are pending. The saved capture uses TestClient, so it does
not exercise network transport. Section 8 describes the separate loopback run.
HTTP 500 handling has no dedicated test. Factual review, actual model output,
failure cases 3 and 4 (invalid LLM JSON and missing LLM fields), and the full
end-to-end workflow remain pending. The client is currently a Python function.
The planned integration command is not yet available.
