# AI-Assisted Anonymous Patient and Family Feedback Integration for Hospital Quality Management

## Project Information

- Author: Isata Dionne Koroma
- Programme: AI Consulting & Integration
- Institution: Ironhack
- Week: 3
- Project 1: System Contracts and AI Integration
- Project period: 14–18 December 2026
- Project status: [Day 5 verification and rehearsal complete](#15-day-5-verification-and-rehearsal). Final demonstration pending.

## Quick Start

Use the project root. The workflow requires macOS or Linux with POSIX
`fcntl` locking. Tests ran on macOS. Linux execution remains unverified.
The workflow stops with `LOCK_UNAVAILABLE` if it cannot acquire a file lock.

For a new environment, run `conda create -n hospital-feedback python=3.11.13`.
Activate it and install the eight pinned dependencies on first setup.

```bash
conda activate hospital-feedback
python -m pip install -r requirements.txt
python -m pip check
python -m pytest tests/ -v
```

The tests run offline with synthetic fixtures and temporary credentials.
To check the whole workflow without sending live requests, run
`python -m pytest tests/test_integration.py -v`. See [Section 11](#11-day-3-workflow-and-live-run-instructions)
for the original two-terminal demonstration and [Section 12](#12-day-3-verification)
for the verified result. The included journal already records delivery of
`FB-001`. Running the CLI with that questionnaire, even in a fresh clone,
should stop before the model call. Preserve the journal and example files.

**Privacy limitation.** Use only reviewed synthetic feedback. Free text can
contain names and other identifiers. The application does not automatically
detect or remove them and cannot guarantee anonymity. Nonblank comments go
to the model during live execution. Validated synthetic outputs, including
the original comment, are stored locally in the journal and example files.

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
    D -->|Valid| H0{"Previously processed source_id?"}
    H0 -->|Confirmed or duplicate| E
    H0 -->|New| F["Python: Field Selection"]
    H0 -->|Pending validated output| M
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
3. Reject invalid input and check workflow history before transformation.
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

| Master Guide requirement                               | Verification                                                                                                                                                 |
| ------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1. Create the repository and environment setup         | Git confirmed a working tree. The hospital-feedback environment ran Python 3.11.13 and pip check found no broken requirements.                               |
| 2. Implement source loading and input validation       | 38 tests covered UTF-8 loading, strict questionnaire validation, rejection and preservation of source data.                                                  |
| 3. Implement the destination API client or a safe mock | Both the client and FastAPI mock are implemented. 20 tests covered delivery, validation, authentication, duplicates and failure handling.                    |
| 4. Test both system connections without the LLM        | The verification loaded the local JSON examples and sent FB-001 through the client to the in-process mock. The mock stored one record across three requests. |

### Repository map

| Path                                                                | Responsibility                                                                 |
| ------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| `README.md`, `agents.md`, `contracts.md`                            | Project guide, development rules and authoritative system contracts            |
| `requirements.txt`, `.env.example`, `.gitignore`                    | Dependencies, configuration template and local file exclusions                 |
| `src/input_validation.py`                                           | Load and validate source questionnaires                                        |
| `src/output_validation.py`                                          | Check destination records and transformation consistency                       |
| `src/integration.py`                                                | Coordinate validation, duplicate checks, transformation, delivery and evidence |
| `src/llm_transform.py`, `tests/test_llm_transform.py`               | Qualitative transformation and offline model tests                             |
| `tests/test_integration.py`                                         | Offline workflow tests in temporary directories                                |
| `evidence/day3_prompt_results.json`                                 | Owner-reported live prompt results                                             |
| `evidence/workflow.jsonl`                                           | Generated local workflow history and delivery evidence                         |
| `examples/llm_response.json`, `examples/output_record.json`         | Generated after confirmed model-based delivery                                 |
| `src/mock_api.py`                                                   | Authenticate requests and store synthetic feedback                             |
| `examples/input_valid.json`, `examples/input_invalid.json`          | Synthetic source fixtures from the input contract                              |
| `tests/test_input_validation.py`, `tests/test_destination.py`       | Source and destination tests                                                   |
| `evidence/day2_test_results.txt`, `evidence/day2_api_evidence.json` | Captured test output and sanitized HTTP exchanges                              |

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

| Required failure scenario       | Observed behaviour                                                                                                            |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| 1. Missing required input field | The invalid example lacked source_id and failed validation.                                                                   |
| 2. Invalid input type           | The same example contained a string nursing_care rating. The validator also flagged waiting_time above 5.                     |
| 5. Destination API failure      | The capture shows 503 followed by 201 on retry. Separate tests verified recovery after two failures and stopping after three. |
| 6. Duplicate source record      | Resubmitting FB-001 returned 409. A separate lost-response test also left exactly one stored record.                          |

Tests also covered malformed files, invalid dates and ratings, altered source
data, missing client configuration, HTTP 400 and 401, malformed receipts and
a mismatched response identifier. Client validation stopped invalid submissions
before transmission. Direct mock tests exercised server-side rejection.

### Limits of Day 2 verification

At the end of Day 2, duplicate protection lasted for one mock process.
Section 11 documents the subsequent local history check. The saved capture uses TestClient, so it does
not exercise network transport. Section 8 describes the separate loopback run.
Day 4 added HTTP 500 coverage. Sections 10 and 11 cover the
subsequent model tests and integration command.

## 10. Day 3 qualitative transformation

`src/llm_transform.py` validates the source, handles blank comments in Python
and sends only the original feedback_comment as JSON in a separate user
message. The system prompt and strict JSON schema are fixed. The client
disables retries and response storage. `src/output_validation.py` checks the
three response fields independently of the provider. Invalid JSON, missing
fields, refusals and provider failures stop processing. Only a blank source
comment qualifies for the deterministic fallback.

### Approved prompt decisions

1. Use linguistic emphasis and meaning to choose one primary topic. Preserve
   secondary observations in the summary. The mixed contract example emphasizes
   waiting time and also praises nursing support.
2. Prefer one short sentence. Allow a second when needed to preserve meaning.
   This is a writing instruction, with no hard sentence count in Python.
3. Write summaries in English, preserving the comment's meaning.
4. Use only existing synthetic feedback. The current examples do not cover
   all topics, exclusively negative or neutral feedback, or embedded instructions.
   Testing category acceptance does not demonstrate model classification quality.

### Offline checks

Run `python -m pytest tests/ -q` in the hospital-feedback environment.
On 15 December 2026 the first run had 28 failures and 64 passes due to
the HTTP test double. After switching to HTTPX MockTransport, 92 passed in
2.56 seconds with Python 3.11.13 and OpenAI SDK 3.69.1. The 34 cases in
`tests/test_llm_transform.py` include malformed JSON and missing model fields
(Ironhack failure cases 3 and 4). Responses are offline fixtures only.

### Optional live prompt checks

Run only when authorized to use the course account. The function reads
OPENAI_API_KEY from the process environment at runtime. No destination
configuration is required. The default model is gpt-5.4-mini. If necessary,
pass an authorized model supporting Chat Completions and strict JSON schema
using the model keyword argument. From the repository root in zsh, use
a subshell to limit the lifetime of the hidden key entry.

```zsh
conda activate hospital-feedback
(
  read -rs 'OPENAI_API_KEY?Course API key: ' || exit 1
  echo
  export OPENAI_API_KEY
  python - <<'PY'
import json
from src.input_validation import load_input
from src.llm_transform import transform_feedback

source = load_input("examples/input_valid.json")
for comment in (source["feedback_comment"], "No comment.", "  Très bien  "):
    result = transform_feedback(dict(source, feedback_comment=comment))
    print(json.dumps(result, ensure_ascii=False))
PY
)
```

This makes up to three billable calls and stops on failure. Review the
results against the original comments. Expect waiting_time and mixed for
the first, preserving both observations. For the second expect unknown
for both categories and "Insufficient qualitative information provided."
For the third expect an unknown topic and positive sentiment. These are
review targets. Section 11 links the reported results. This command does
not send records to the destination or check historical duplicates.

## 11. Day 3 workflow and live run instructions

The project owner reported 92 offline passes in 3.67 seconds before Step 4.
The [three live prompt results](evidence/day3_prompt_results.json) reproduce
the owner's VS Code Terminal report and factual review. These standalone
calls did not establish a delivery or seed the workflow history.

### Original run procedure from the project root in two zsh terminals

**FB-001 has already been delivered.** The preserved journal blocks another
submission before the model call, even after restarting the mock. Keep this
history intact. To review the completed run, use the files in Section 12.
The commands below document the original run in a workspace with no prior
delivery of this identifier.

Use the same local test key for both destination prompts. Keep it separate
from the OpenAI course key. Input is hidden and scoped to each subshell.
The commands use process environment variables. No configuration file is read.

**Terminal 1** starts the local single-worker mock.

```zsh
conda activate hospital-feedback
(
  read -rs 'DESTINATION_API_KEY?Local mock key: ' || exit 1
  echo
  export DESTINATION_API_KEY
  python -m uvicorn src.mock_api:create_app --factory --host 127.0.0.1 --port 8000
)
```

Wait for Uvicorn to report successful startup. Leave it running.

**Terminal 2** submits the synthetic source. A new non-empty comment makes
one billable OpenAI request. The model defaults to gpt-5.4-mini.

```zsh
conda activate hospital-feedback
(
  read -rs 'DESTINATION_API_KEY?Same local mock key: ' || exit 1
  echo
  read -rs 'OPENAI_API_KEY?Course OpenAI key: ' || exit 1
  echo
  export DESTINATION_API_KEY OPENAI_API_KEY
  export DESTINATION_API_URL=http://127.0.0.1:8000/api/feedback
  python -m src.integration examples/input_valid.json
)
```

Check the printed receipt and the last response in `evidence/workflow.jsonl`.
Successful delivery requires HTTP 201, status created and source_id FB-001.
Review the generated summary against the original feedback. Stop the mock
with Control-C in Terminal 1.

### Evidence and retry behaviour

Each line of the journal contains a UTC timestamp, source identifier when
available and a processing event. It stores the validated synthetic payload,
attempts and checked receipts, excluding credentials and raw provider errors.
The last confirmed model-based run updates both example JSON files. A blank
comment takes the Python fallback and records the output in the journal only.

Run from a single project root on macOS or Linux. A POSIX file lock serializes
local runs. A recorded 201 or 409 blocks the identifier before transformation,
including after mock restarts. A 409 does not confirm delivery. If a validated
output is pending, rerunning the same source revalidates and reuses that output.
A changed questionnaire under the same pending ID is rejected. Keep the journal
intact. Other working copies and direct API submissions do not share this
history. A crash before a result is recorded may require another model call.
The mock and journal cannot guarantee exactly-once delivery across crashes.

### Step 4 offline verification

On 15 December 2026, `conda run -n hospital-feedback python -m pytest tests/ -q --tb=short`
reported **105 passed in 2.79 seconds**, including 13 workflow tests. These
used temporary directories, a simulated model boundary and the in-process
FastAPI mock. They covered the CLI, comment-only request, fallback, input and
output rejection, provider failure, missing configuration, retry recovery,
duplicate history, and corrupt history. These tests used temporary receipts.

## 12. Day 3 verification

All four Ironhack Day 3 requirements were completed on 15 December 2026.
The project owner independently reported **105 tests passed in 4.25 seconds**
in the VS Code Terminal. Section 11 records the earlier offline run separately.

| Official requirement                                   | Verification                                                                                                                                                                                                                                                 |
| ------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1. Write and test the prompt                           | The owner ran [PT-13, PT-14 and PT-15](evidence/day3_prompt_results.json) live and reviewed all three classifications and summaries for factual consistency.                                                                                                 |
| 2. Call the LLM with only the required fields          | [The transformation](src/llm_transform.py) sends only `feedback_comment` as questionnaire data, separately from system instructions. [Offline request tests](tests/test_llm_transform.py) check the serialized messages. The owner confirmed live execution. |
| 3. Validate the LLM output against the output contract | [Python validation](src/output_validation.py) enforces the exact three fields, allowed categories and non-blank summary. The journal records successful transformation and output validation.                                                                |
| 4. Complete one end-to-end run                         | [The workflow journal](evidence/workflow.jsonl) records the validated record, first POST attempt and matching HTTP 201 receipt for FB-001.                                                                                                                   |

### Verified live delivery

The five journal events span 15:23:19–15:23:22 UTC. The [destination record](examples/output_record.json)
preserves every field from the [source questionnaire](examples/input_valid.json),
including the original comment, metadata and all six ratings. Its three
qualitative fields match the [saved model response](examples/llm_response.json).
Python assigned `transformation_method` the value `llm`.

| Field                | Recorded value                                               |
| -------------------- | ------------------------------------------------------------ |
| Source identifier    | `FB-001`                                                     |
| Topic                | `waiting_time`                                               |
| Sentiment            | `mixed`                                                      |
| Summary              | The nurses were supportive, but waiting times were too long. |
| Destination request  | `POST /api/feedback`, attempt 1                              |
| Destination response | HTTP 201, `{"status": "created", "source_id": "FB-001"}`     |

The standalone PT-13 test used the same input. Its summary includes “the”
before “waiting times”. Each evidence file retains the wording from its own run.

### Review findings and limitations

The read-only review found no exposed credentials or identifiable patient data
in the Day 3 changes. The journal includes complete synthetic comments and
ratings. Only use synthetic records. The journal documents application events
and does not independently capture the provider request. Request field
selection was checked in the code and offline tests.

Local history depends on the project directory and a POSIX file lock. The
mock loses stored records on restart. Journal entries and example exports
are separate writes, so interruption after a confirmed response can leave
the examples incomplete. Structural validation cannot determine factual
accuracy. The three prompt examples cover only a subset of topics and sentiments.

## 13. Day 4 reliability test plan

Use temporary directories and offline provider fixtures. Preserve the live
journal and example files. Section 14 records the observed results.

1. Recheck the six mandatory failure cases through the coordinator. Cover
   missing input, wrong input type, malformed model JSON, missing model field,
   destination failure and duplicate ID. Assert which calls were blocked
   and verify that no failed case records a false success.
2. Exercise HTTP 500 recovery and exhaustion, timeouts and malformed or
   mismatched receipts. Verify the three-attempt limit and one transformation.
3. Submit the same ID concurrently, then simulate a lost acknowledgement,
   a mock restart and an interrupted example export. Check duplicate handling
   and distinguish confirmed delivery from incomplete evidence.
4. Inspect error logs and journal entries for synthetic credential leakage.
   Check that provider errors never trigger the blank-comment fallback.

## 14. Day 4 results

On 16 December 2026, the macOS baseline passed 105 tests in 3.87 seconds.
The project owner separately reported 105 passes in 5.24 seconds. After
adding 46 cases, the [offline transcript](evidence/day4_test_results.txt)
records **151 passed in 9.44 seconds** under Python 3.11.13. All eight direct
pins matched the installed versions. `python -m pip check` found no broken
requirements. No package was upgraded or added.

### Mandatory failure evidence

[Six observed failure cases](evidence/day4_failure_cases.json) were captured
from pytest properties in the same run. Each test used a temporary journal,
a simulated model interface and an in-process destination. Counts cover the
failing submission only. The duplicate test first established a delivery
in its own temporary environment.

| Failure                        | Model calls | POST attempts | Observed error              |
| ------------------------------ | ----------: | ------------: | --------------------------- |
| Missing feedback_comment       |           0 |             0 | INPUT_VALIDATION_FAILED     |
| Boolean communication rating   |           0 |             0 | INPUT_VALIDATION_FAILED     |
| Malformed model JSON           |           1 |             0 | LLM_INVALID_JSON            |
| Missing summary                |           1 |             0 | LLM_SCHEMA_INVALID          |
| Three HTTP 503 responses       |           1 |             3 | DESTINATION_RETRY_EXHAUSTED |
| Previously processed source_id |           0 |             0 | DUPLICATE_SOURCE            |

No failing submission created a new destination record. To inspect just these
cases, run `python -m pytest tests/test_integration.py -k mandatory_failure -v`.
Normal test runs do not replace the saved evidence. To inspect fresh measured
counts, add `-o junit_family=legacy --junitxml=/tmp/hospital-feedback-results.xml`
and look for each test's `day4` property in that temporary XML report.

### Duplicate protection, failures and recovery

- Two local processes competed for the same synthetic ID. The test observed
  one simulated transformation, one POST and one duplicate rejection.
- The workflow validates recorded payloads, request attempts and response
  associations before proceeding. Malformed or truncated history stops
  execution with `HISTORY_INVALID`. Preserve it for investigation.
- Valid 500 and 503 error receipts and transport failures allow up to three
  attempts. Tests covered recovery, exhaustion, connection and read timeouts,
  unexpected statuses and invalid receipts. A verified 409 blocks repeat
  processing without establishing success. An unverified receipt cannot
  authorize recovery or confirm delivery.
- After interruption, the same source can reuse a validated pending record.
  If the mock stored the record before the response was recorded, a 409 on
  retry leaves the delivery unconfirmed. A person must reconcile that case.
- Each example file is replaced atomically. If export fails after a verified
  201, `EVIDENCE_EXPORT_FAILED` distinguishes local export failure from delivery
  failure. Only for a repair, run `python -m src.integration --recover-examples
path/to/original.json` with the matching source. This replaces the two local
  examples from confirmed model-based history without calling either API.
  Do not use this on the preserved Day 3 files during testing.
- Error events include the stage, stable error code and a concise reason.
  Tests checked synthetic secrets in timeout, provider and malformed response
  paths, and excluded rejected input identifiers from logs. History and lock
  errors stop before journal writes.

### Urgent human review

After validation, Python records `urgent_human_review_required` in the journal
and writes a warning when the topic is `patient_safety`. All five sentiments
were tested. A resumed delivery reuses the recorded flag. The event adds no
destination or model fields and sends no alert. A person must review flagged
feedback. The rule cannot determine clinical risk, verify an incident or
establish that unflagged feedback is safe.

### Verification boundaries

SHA-256 checks matched for all four existing examples, both Day 2 evidence
files, the Day 3 prompt results and the live workflow journal. The existing
FB-001 receipt and output were checked read-only. Day 4 made no live model
or destination requests.

Prompt-injection fixtures checked message separation and rejection of extra
fields. Offline tests cannot guarantee live model resistance to manipulation,
factual accuracy or clinical safety. Human review remains necessary. The
journal assumes a trusted local filesystem. It cannot detect every edit or
guarantee exactly-once delivery across independent copies, restarts or crashes.
The two example files are separate writes. Direct package pins do not lock
all transitive dependencies. A fresh Linux installation was not tested.

## 15. Day 5 Verification and Rehearsal

### Clean-environment verification

On 16 December 2026, the application was verified in an independent
Conda environment using the committed Day 4 project.

| Verification item                          | Result                   |
| ------------------------------------------ | ------------------------ |
| Verified commit                            | a9bc768                  |
| Conda environment                          | hospital-feedback-verify |
| Python version                             | 3.11.13                  |
| Automated tests                            | 151 passed               |
| Execution duration                         | 10.54 seconds            |
| Dependency consistency                     | Passed                   |
| Additional manual dependency installations | None                     |

The verification used a fresh local checkout and an independently
created environment. The automated tests were executed offline.
Other operating systems were not independently verified.

See [Day 5 clean-environment verification report](evidence/day5_clean_environment.md).

### Technical rehearsal and recovery

An isolated technical rehearsal was performed using synthetic
questionnaire FB-DEMO-001.

Input validation, live OpenAI transformation and output validation
completed successfully. The initial destination submission returned
HTTP 401 Unauthorized. A subsequent execution rejected invalid local
destination configuration.

After correcting destination authentication, the integration recovered
its previously validated output, revalidated the record and delivered
it successfully to the simulated destination with HTTP 201 Created.

The journal records one validated transformation event and one
previous-output recovery event. The successful recovery did not require
another LLM transformation.

A separate invalid-input demonstration identified three validation
errors and prevented further processing.

The complete rehearsal history, including failures and successful
recovery, has been preserved.

- [Day 5 rehearsal journal](evidence/day5_rehearsal.jsonl)
- [Synthetic rehearsal questionnaire](evidence/day5_rehearsal_input.json)

The mock destination is not a production hospital information system.
No real patient data was used.

## 16. Final Submission Evidence

| Mandatory deliverable                      | Repository location                                                                                                |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------ |
| Working integration                        | [src/](src/)                                                                                                       |
| Complete README                            | [README.md](README.md)                                                                                             |
| Agent development instructions             | [agents.md](agents.md)                                                                                             |
| Input, LLM and output contracts            | [contracts.md](contracts.md)                                                                                       |
| Valid input example                        | [input_valid.json](examples/input_valid.json)                                                                      |
| Invalid input example                      | [input_invalid.json](examples/input_invalid.json)                                                                  |
| Generated LLM result                       | [llm_response.json](examples/llm_response.json)                                                                    |
| Destination-system result                  | [output_record.json](examples/output_record.json), [workflow.jsonl](evidence/workflow.jsonl)                       |
| Failure-case evidence                      | [day4_failure_cases.json](evidence/day4_failure_cases.json), [day5_rehearsal.jsonl](evidence/day5_rehearsal.jsonl) |
| Dependency information                     | [requirements.txt](requirements.txt)                                                                               |
| Environment variable names without secrets | [.env.example](.env.example)                                                                                       |

Additional Day 5 evidence:

- [Clean-environment verification](evidence/day5_clean_environment.md)
- [Technical rehearsal journal](evidence/day5_rehearsal.jsonl)
- [Actual synthetic rehearsal input](evidence/day5_rehearsal_input.json)
