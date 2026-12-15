# Coding Agent Instructions

## Project: AI-Assisted Anonymous Patient and Family Feedback Integration for Hospital Quality Management

## 1. Project Purpose

The purpose of this project is to develop a small, reliable AI integration between two systems for hospital quality management.

The integration processes synthetic digitized anonymous patient and family feedback questionnaires containing quantitative satisfaction ratings and qualitative feedback comments.

The project connects:

- Source system: Digitized anonymous hospital feedback questionnaires in JSON format.
- Destination system: Simulated Hospital Quality Management System through a REST API.

Deterministic Python code is responsible for input validation, quantitative data processing, output validation, duplicate detection and API communication.

The LLM performs one defined transformation of qualitative feedback into structured topic classifications, sentiment analysis results and concise summaries.

The coding agent must support the implementation of this integration according to the system contracts defined in contracts.md and the official Ironhack Project 1 requirements.

The primary objectives are reliability, data integrity, traceability, controlled AI integration and reproducibility.

The coding agent is a development assistant and must not become an autonomous component of the application.

## 2. Active Scope

The coding agent must implement a small, reliable AI integration within the following defined scope:

### Source System

- Load synthetic anonymous patient and family feedback from local JSON files.
- Validate incoming records according to the input contract.
- Preserve original questionnaire identifiers, metadata and satisfaction ratings.

### Deterministic Processing

- Use Python for input validation.
- Process and preserve quantitative satisfaction ratings.
- Select only the qualitative feedback_comment field for the LLM.
- Handle empty qualitative feedback using the predefined fallback mechanism.
- Assemble and validate the final output record.
- Handle duplicate source records.

### LLM Integration

- Implement one direct LLM transformation.
- Classify qualitative feedback using predefined topic categories.
- Determine sentiment using predefined sentiment categories.
- Generate concise and factual summaries.
- Return structured JSON according to the LLM contract.
- Validate the LLM response before further processing.

### Destination System

- Implement a safe mock REST API representing the Hospital Quality Management System.
- Transmit validated records using HTTP POST.
- Implement authentication, limited retries and duplicate protection.
- Handle destination API responses and failures.

### Reliability and Testing

- Implement a complete end-to-end happy path.
- Implement and test all six required failure cases.
- Prevent invalid records from reaching the destination system.
- Record request, response and error evidence.
- Maintain source traceability throughout the workflow.

### Documentation

- Follow the repository structure recommended by Ironhack.
- Maintain README.md, agents.md and contracts.md.
- Provide valid and invalid input examples.
- Record actual generated results and testing evidence.
- Document dependencies, environment variables and execution instructions.

The coding agent must follow the official five-day Ironhack work plan and must not expand the project beyond the agreed scope without explicit approval.

## 3. System Contracts

The contracts.md file is the authoritative specification for the integration.

The coding agent must read and follow all three system contracts before implementing or modifying application code.

### Input Contract

- Follow all required and optional input field specifications.
- Enforce defined data types, permitted values and validation rules.
- Reject invalid input before calling the LLM.
- Preserve original questionnaire data.
- Use only synthetic feedback records.

### LLM Contract

- Send only the qualitative feedback_comment field to the LLM.
- Perform one defined qualitative feedback transformation.
- Return exactly three fields: topic, sentiment and summary.
- Enforce the predefined topic and sentiment categories.
- Prevent unsupported information and unauthorized data modifications.
- Implement the predefined deterministic fallback for empty comments.
- Validate the LLM response before further processing.

### Output Contract

- Assemble the final record using deterministic Python code.
- Preserve original identifiers, metadata, satisfaction ratings and feedback comments.
- Include the validated qualitative transformation.
- Assign the transformation_method field through Python.
- Validate the complete output before API transmission.
- Maintain source traceability and record delivery evidence.
- Prevent duplicate destination records.

### Contract Compliance Rules

- Do not change field names, data types or allowed values without explicit approval.
- Do not introduce additional required fields without approval.
- Do not bypass validation checkpoints.
- Do not modify the contracts to accommodate incorrect implementation.
- If a contract requirement is unclear or inconsistent, report the issue before proceeding.
- Implementation and testing must remain consistent with contracts.md.

## 4. Repository Map

The coding agent must follow the repository structure recommended by Ironhack.

```text
ai-hospital-feedback-integration/
├── README.md
├── agents.md
├── contracts.md
├── src/
│   ├── input_validation.py
│   ├── llm_transform.py
│   ├── output_validation.py
│   └── integration.py
├── examples/
│   ├── input_valid.json
│   ├── input_invalid.json
│   ├── llm_response.json
│   └── output_record.json
├── tests/
├── requirements.txt
└── .env.example
```

### Documentation Files

- README.md: Project purpose, setup instructions, execution instructions and repository map.
- agents.md: Instructions and restrictions for the coding agent.
- contracts.md: Authoritative input, LLM and output contracts.

### Application Files

- src/input_validation.py: Source data validation.
- src/llm_transform.py: Direct LLM transformation of qualitative feedback.
- src/output_validation.py: Validation of the LLM response and final output record.
- src/integration.py: Workflow coordination, output assembly, destination API communication and failure handling.

### Example Files

- examples/input_valid.json: Valid synthetic feedback record.
- examples/input_invalid.json: Invalid synthetic feedback record.
- examples/llm_response.json: Actual generated LLM response.
- examples/output_record.json: Successfully validated destination record.

### Testing

- tests/: Automated tests for the happy path, validation rules and required failure cases.

### Configuration Files

- requirements.txt: Required Python dependencies.
- .env.example: Required environment variable names without actual credentials.

### Repository Rules

- Maintain separation of responsibilities between application files.
- Follow the agreed system contracts.
- Do not combine all application logic into one file.
- Do not introduce unnecessary files or dependencies.
- Additional files must have a justified implementation purpose.
- Update the repository documentation when approved structural changes occur.
- Never commit API credentials or other secrets.

## 5. Commands to Run and Test

All commands must be executed from the project root directory.

### Environment Setup

Create a dedicated Conda environment:

```bash
conda create -n hospital-feedback python=3.11
```

Activate the environment:

```bash
conda activate hospital-feedback
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

### Environment Variables

Create a local environment configuration file:

```bash
cp .env.example .env
```

Configure the required API credentials locally without exposing secrets.

### Run the Integration

Execute the integration with a valid synthetic input record:

```bash
python -m src.integration examples/input_valid.json
```

### Test Invalid Input

Execute the integration with an invalid synthetic input record:

```bash
python -m src.integration examples/input_invalid.json
```

### Run Automated Tests

Execute the automated test suite:

```bash
python -m pytest tests/ -v
```

### Execution and Testing Rules

- Run all commands from the project root directory.
- Use the dedicated project environment.
- Test source and destination connections before adding the LLM.
- Test the complete happy path.
- Test all six required failure cases.
- Verify that invalid records never reach the destination system.
- Record actual execution results and testing evidence.
- Never fabricate successful execution or test results.
- Update the commands if approved implementation changes require adjustments.

These commands represent the planned execution interface and must be verified during implementation.

## 6. Definition of Done

The project is considered complete only when the official Ironhack Project 1 requirements and the agreed system contracts have been fulfilled.

### Functional Requirements

- One clearly defined real-life healthcare use case.
- One named source system and one named destination system.
- Documented input, LLM and output contracts.
- A successfully executed end-to-end happy path.
- One defined LLM transformation of qualitative feedback.
- Deterministic processing of quantitative satisfaction ratings.
- Successful output validation before API transmission.
- Confirmed delivery to the simulated destination system.
- Complete source traceability.

### Reliability Requirements

The project must implement and test the following six failure cases:

1. Missing required input field.
2. Invalid input field type.
3. Invalid JSON response from the LLM.
4. Missing required LLM output field.
5. Destination API failure.
6. Duplicate source record.

Additional project-specific validation must cover:

- Satisfaction ratings outside the permitted range.
- Invalid topic or sentiment categories.
- Unauthorized modification of original questionnaire data.
- Empty qualitative feedback and deterministic fallback behaviour.

### Documentation Requirements

- Complete README.md with setup and execution instructions.
- Complete agents.md used during implementation.
- Complete contracts.md.
- Valid and invalid synthetic input examples.
- Actual generated LLM response.
- Validated destination record.
- Destination API response evidence.
- Error and testing evidence.
- Dependency information.
- Environment variable names without secrets.

### Verification Requirements

- Execute the integration successfully in the configured environment.
- Run the automated test suite.
- Verify that invalid records cannot reach the destination system.
- Verify that duplicate requests cannot create duplicate destination records.
- Verify that original questionnaire information remains unchanged.
- Verify that API credentials are not exposed.
- Record actual execution and testing results.

### Final Delivery

- Prepare the required Day 5 demonstration.
- Demonstrate the successful integration workflow.
- Demonstrate at least one failure case.
- Explain an implementation decision from agents.md.
- Submit the required Project 1 repository link.

The coding agent must not declare the project complete until the required functionality has been implemented, tested and supported by reproducible evidence.

Incomplete requirements, failed tests and unresolved issues must be reported explicitly.

The coding agent must never fabricate implementation results, API responses, test results or completion status.

## 7. Rules for Handling Secrets

The coding agent must follow secure credential management practices throughout development, testing and documentation.

### Environment Variables

The following environment variables are planned for the integration:

- OPENAI_API_KEY
- DESTINATION_API_KEY
- DESTINATION_API_URL

Actual API credentials must be stored locally in a .env file and loaded through environment variables.

### Credential Management Rules

- Never hardcode API keys or authentication credentials in Python files.
- Never expose API keys in prompts or LLM requests.
- Never print API keys in terminal output.
- Never include credentials in logs or error messages.
- Never include actual credentials in documentation or example JSON files.
- Never commit the .env file to Git or GitHub.
- Never disclose credentials in screenshots or demonstration recordings.
- Never request that credentials be pasted into a coding agent conversation.

### Environment Configuration Template

The .env.example file must contain only the required environment variable names and safe placeholder values.

No actual credentials may be included.

### Git Repository Protection

Create and maintain a .gitignore file that excludes:

- .env
- Local secret configuration files.
- Python cache files.
- Local development environments.

Before committing or pushing changes, verify that no credentials or sensitive information are included.

### Missing or Invalid Credentials

- Detect missing required credentials before executing the relevant API request.
- Return a clear configuration error.
- Do not expose credential values in error messages.
- Do not fabricate successful authentication or API responses.

### Healthcare Data Protection

- Use exclusively synthetic questionnaire data.
- Do not access real patient records or hospital databases.
- Do not process personally identifiable patient information.
- Apply data minimization when communicating with the LLM.
- Record only non-sensitive execution and testing evidence.

The coding agent must report any suspected credential exposure immediately.

Exposed credentials must be revoked or rotated before further use.

## 8. Rules for Changing Files

The coding agent must follow controlled file modification practices throughout project development.

### General File Modification Rules

- Read the existing project documentation before creating or modifying files.
- Follow the agreed repository structure.
- Modify only files relevant to the current development task.
- Preserve existing valid content and functionality.
- Avoid unnecessary duplication of code or documentation.
- Keep changes small, focused and understandable.
- Explain the purpose of significant modifications.

### Protected Project Documentation

The following files define the agreed project requirements:

- contracts.md
- agents.md
- README.md

The coding agent must not change system contracts, project scope or implementation restrictions without explicit approval.

If inconsistencies are identified, the coding agent must report them and propose corrections before modifying the relevant specifications.

### Application Code Changes

- Maintain separation of responsibilities between Python modules.
- Follow the defined input, LLM and output contracts.
- Do not bypass validation or authentication mechanisms.
- Do not remove existing error-handling functionality.
- Do not introduce unnecessary dependencies.
- Test affected functionality after implementing changes.

### Testing and Evidence

- Do not modify tests merely to make incorrect implementation pass.
- Do not fabricate generated outputs, API responses or test results.
- Preserve the original synthetic source records.
- Clearly distinguish illustrative examples from actual execution evidence.
- Document unresolved errors and failed tests.

### Approval Requirements

Explicit approval is required before:

- Changing the project scope.
- Modifying system contracts.
- Changing required fields or allowed category values.
- Introducing additional technologies or dependencies.
- Deleting existing project files.
- Making significant architectural changes.
- Committing or pushing changes to GitHub.

### Development Workflow

Before implementing a task, the coding agent must:

1. Review the relevant project instructions.
2. Identify the files that require modification.
3. Explain the proposed changes.
4. Implement only the authorized changes.
5. Run the relevant validation checks and tests.
6. Report the actual results and remaining issues.

The project owner retains final control over project decisions, file modifications and repository submission.

## 9. Work That Is Out of Scope

The coding agent must not implement functionality beyond the agreed project scope.

### AI Architecture Restrictions

The following technologies and architectures are excluded:

- Model Context Protocol (MCP).
- Retrieval-Augmented Generation (RAG).
- Autonomous AI agents.
- Multi-agent systems.
- Agent orchestration frameworks.
- Multi-tenant architecture.
- Model training or fine-tuning.
- Unnecessary additional LLM transformations.

### Healthcare System Restrictions

The following activities are excluded:

- Processing real patient or family member data.
- Accessing electronic health records.
- Connecting to real hospital information systems.
- Accessing real hospital databases.
- Processing personally identifiable patient information.
- Making clinical decisions.
- Providing medical diagnoses or treatment recommendations.
- Automated clinical incident investigation.
- Automated patient safety decisions.

### Input Processing Restrictions

The following functionality is excluded:

- Optical Character Recognition (OCR).
- Scanning paper questionnaires.
- Automated handwriting recognition.
- Questionnaire digitization.
- Audio transcription.

The project assumes that anonymous feedback questionnaires have already been digitized into JSON format.

### Additional Application Features

The following functionality is outside the agreed scope:

- Graphical user interfaces.
- Gradio or Streamlit applications.
- Interactive dashboards.
- Mobile applications.
- Automated email notifications.
- Production cloud deployment.
- Complex database infrastructure.

### Scope Control Rules

- Do not introduce excluded technologies or functionality.
- Do not expand the project without explicit approval.
- Do not prioritize optional features over mandatory requirements.
- Do not introduce unnecessary architectural complexity.
- Focus on one source system, one defined LLM transformation and one destination system.
- Prioritize reliability, validation, traceability and reproducibility.

The project must remain a small, controlled and demonstrable AI integration.

Codex may assist with development, but autonomous AI agents must not become part of the application architecture.
