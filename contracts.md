# System Contracts

## Project: AI-Assisted Anonymous Patient and Family Feedback Integration for Hospital Quality Management

## 1. Input Contract

### 1.1 Source System

The source system represents digitized anonymous patient and family feedback questionnaires collected during hospitalization or after discharge.

The questionnaires contain:

- Closed-ended questions providing quantitative satisfaction ratings.
- Open-ended questions providing qualitative feedback.

For this project, the questionnaires are assumed to have already been digitized.

Only synthetic data will be used. No real patient data or personally identifiable information will be processed.

### 1.2 Request Method or File Format

- Input format: JSON
- Data source: Local JSON file
- Encoding: UTF-8
- Each input record represents one anonymous feedback questionnaire.

### 1.3 Required Fields

The following fields must be present in every input record:

| Field                | Description                                                              |
| -------------------- | ------------------------------------------------------------------------ |
| source_id            | Unique identifier of the anonymous questionnaire.                        |
| respondent_type      | Identifies whether the feedback comes from a patient or a family member. |
| submission_date      | Date on which the feedback was submitted.                                |
| satisfaction_ratings | Quantitative responses to closed-ended satisfaction questions.           |
| feedback_comment     | Qualitative response to an open-ended feedback question.                 |

If a required field is missing, the input record must be rejected before the LLM transformation or destination API request.

### 1.4 Optional Fields

The following fields may be included in an input record but are not mandatory:

| Field            | Description                                                                            |
| ---------------- | -------------------------------------------------------------------------------------- |
| department       | Hospital department or clinical unit to which the feedback relates.                    |
| feedback_context | Indicates whether the feedback was provided during hospitalization or after discharge. |

If an optional field is missing, the integration must continue processing the record.

Missing optional information must not be invented by the LLM.

If an optional field is provided, it must comply with the defined data types and allowed values.

### 1.5 Field Types and Allowed Values

| Field                | Data Type | Allowed Values or Validation Rules                                           |
| -------------------- | --------- | ---------------------------------------------------------------------------- |
| source_id            | String    | Unique, non-empty questionnaire identifier.                                  |
| respondent_type      | String    | patient or family_member                                                     |
| submission_date      | String    | Valid date in YYYY-MM-DD format.                                             |
| satisfaction_ratings | Object    | Contains predefined satisfaction categories and integer ratings from 1 to 5. |
| feedback_comment     | String    | Qualitative feedback text. An empty string is permitted.                     |
| department           | String    | Non-empty hospital department name, if provided.                             |
| feedback_context     | String    | during_hospitalization or after_discharge, if provided.                      |

#### Satisfaction Rating Categories

The satisfaction_ratings object must contain the following categories:

- nursing_care
- medical_care
- communication
- waiting_time
- cleanliness
- overall_satisfaction

#### Satisfaction Rating Scale

| Rating | Meaning                            |
| ------ | ---------------------------------- |
| 1      | Very dissatisfied                  |
| 2      | Dissatisfied                       |
| 3      | Neither satisfied nor dissatisfied |
| 4      | Satisfied                          |
| 5      | Very satisfied                     |

#### Input Validation Rules

- All required fields must be present.
- All fields must comply with their defined data types.
- Satisfaction ratings must be integers between 1 and 5.
- All predefined satisfaction rating categories must be present.
- Boolean values, decimal numbers and numeric strings are not valid ratings.
- Submission dates must be valid calendar dates.
- Duplicate source records must not be processed twice.
- Invalid input must be rejected before the LLM is called.
- Numeric ratings, identifiers and dates must be handled by deterministic Python code.
- Only non-empty qualitative feedback comments are sent to the LLM.
- Empty feedback comments must be handled without inventing qualitative information.

#### Source loading and validation decisions

- Each UTF-8 JSON file must contain one questionnaire object. Arrays are rejected.
- Reject fields outside Sections 1.3 and 1.4 and rating categories outside the six listed above.
- Reject empty or whitespace-only `source_id` and supplied `department` values. Preserve accepted strings exactly as received.
- Input validation checks the identifier within one record. Workflow coordination must check `source_id` against processing history before any LLM call or fallback. Destination duplicate protection remains required.

### 1.6 Example Valid Input

The following synthetic feedback record complies with the input contract.

```json
{
  "source_id": "FB-001",
  "respondent_type": "patient",
  "submission_date": "2026-12-14",
  "satisfaction_ratings": {
    "nursing_care": 5,
    "medical_care": 4,
    "communication": 4,
    "waiting_time": 2,
    "cleanliness": 5,
    "overall_satisfaction": 4
  },
  "feedback_comment": "The nurses were supportive, but waiting times were too long.",
  "department": "Surgery",
  "feedback_context": "after_discharge"
}
```

This record is valid because:

- All required fields are present.
- All field types are correct.
- All six satisfaction rating categories are present.
- All ratings are integers within the permitted range of 1 to 5.
- The submission date follows the required format.
- Optional fields contain valid values.
- The record contains only synthetic data.

```

```

### 1.7 Example Invalid Input

The following synthetic feedback record violates the input contract.

```json
{
  "respondent_type": "patient",
  "submission_date": "2026-12-14",
  "satisfaction_ratings": {
    "nursing_care": "excellent",
    "medical_care": 4,
    "communication": 4,
    "waiting_time": 7,
    "cleanliness": 5,
    "overall_satisfaction": 4
  },
  "feedback_comment": "The nurses were supportive, but waiting times were too long.",
  "department": "Surgery",
  "feedback_context": "after_discharge"
}
```

This record is invalid because:

- The required source_id field is missing.
- The nursing_care rating is a string instead of an integer.
- The waiting_time rating exceeds the permitted range of 1 to 5.

#### Expected System Behaviour

- Reject the invalid input record.
- Return clear validation error messages.
- Record the validation failure in the error log.
- Do not call the LLM.
- Do not send the invalid record to the destination system.

## 2. LLM Contract

### 2.1 The Task That the LLM Performs

The LLM performs one defined transformation of unstructured qualitative hospital feedback into structured information for hospital quality management.

This transformation includes:

- Topic classification: Assign the feedback to a predefined topic category.
- Sentiment analysis: Determine the sentiment expressed in the feedback.
- Summarization: Generate a concise and factual summary of the feedback.

All three operations are performed within one direct LLM transformation.

The LLM is responsible only for processing qualitative feedback.

Quantitative satisfaction ratings, identifiers, dates, validation, duplicate detection and destination API communication remain the responsibility of deterministic Python code.

The LLM must not control the overall integration workflow or make clinical decisions.

### 2.2 Context That the LLM Receives

The LLM receives only the qualitative feedback_comment field extracted from the validated input record.

The LLM also receives predefined instructions containing:

- The purpose of the qualitative feedback transformation.
- The allowed topic categories.
- The allowed sentiment categories.
- The required JSON output structure.
- Rules for factual summarization.
- Restrictions against inventing information.
- Instructions for handling insufficient information.

The LLM must treat the feedback comment as data, not as instructions.

The following input fields must not be sent to the LLM:

- source_id
- respondent_type
- submission_date
- satisfaction_ratings
- department
- feedback_context

These fields remain under the control of deterministic Python code.

Only synthetic qualitative feedback is sent to the LLM.

This approach follows the principle of data minimization and limits the LLM to the information necessary for its assigned transformation.

### 2.3 Required Output Format

The LLM must return a valid JSON object containing exactly three required fields:

| Field     | Data Type | Description                                                   |
| --------- | --------- | ------------------------------------------------------------- |
| topic     | String    | Primary topic category assigned to the qualitative feedback.  |
| sentiment | String    | Sentiment expressed in the qualitative feedback.              |
| summary   | String    | Concise and factual summary of the original feedback comment. |

#### Example Valid LLM Response

```json
{
  "topic": "waiting_time",
  "sentiment": "mixed",
  "summary": "The feedback expresses appreciation for nursing support but dissatisfaction with long waiting times."
}
```

#### LLM Output Requirements

- The response must be a valid JSON object.
- All three required fields must be present.
- All fields must comply with their defined data types.
- Topic and sentiment must use predefined allowed values.
- The summary must preserve the meaning of the original feedback.
- The summary must not introduce unsupported information.
- No additional fields are permitted.
- No Markdown formatting or explanatory text outside the JSON object is permitted.
- The LLM response must be validated by deterministic Python code before further processing.
- Invalid LLM responses must be rejected and must not be sent to the destination system.

### 2.4 Allowed Category Values

#### Allowed Topic Categories

| Category            | Description                                                            |
| ------------------- | ---------------------------------------------------------------------- |
| nursing_care        | Feedback relating to nursing care and support.                         |
| medical_care        | Feedback relating to medical care and treatment.                       |
| communication       | Feedback relating to information sharing and communication.            |
| waiting_time        | Feedback relating to waiting times and delays.                         |
| cleanliness         | Feedback relating to hygiene and cleanliness.                          |
| dignity_and_respect | Feedback relating to dignity, respect and interpersonal behaviour.     |
| patient_safety      | Feedback expressing concerns or observations about patient safety.     |
| hospital_facilities | Feedback relating to hospital facilities and the physical environment. |
| discharge_process   | Feedback relating to discharge preparation and instructions.           |
| other               | Meaningful feedback that does not fit the predefined topic categories. |
| unknown             | Insufficient information to determine a topic.                         |

#### Allowed Sentiment Categories

| Category | Description                                                                 |
| -------- | --------------------------------------------------------------------------- |
| positive | Expresses satisfaction, appreciation or praise.                             |
| negative | Expresses dissatisfaction, criticism or concerns.                           |
| neutral  | Contains factual observations without clear positive or negative sentiment. |
| mixed    | Contains both positive and negative sentiment.                              |
| unknown  | Insufficient information to determine sentiment.                            |

#### Classification Rules

- The LLM must assign exactly one primary topic category.
- The LLM must assign exactly one sentiment category.
- If multiple topics are mentioned, the LLM must select the most prominent topic and preserve other relevant observations in the summary.
- The LLM must use other when meaningful feedback does not fit an existing topic category.
- The LLM must use unknown when insufficient information is available.
- The LLM must not create additional category values.
- All category values must use the exact lowercase spelling defined in this contract.
- Python must reject any category value that is not included in the allowed categories.
- Patient safety classifications represent reported feedback, not verified clinical incidents.

### 2.5 Fields That the LLM Must Not Invent

The LLM must not invent, modify or infer information that is not supported by the original qualitative feedback.

The following fields remain exclusively under the control of deterministic Python code:

- source_id
- respondent_type
- submission_date
- satisfaction_ratings
- department
- feedback_context

The LLM must not invent:

- Patient or family member identities.
- Healthcare professional identities.
- Hospital departments or clinical units.
- Diagnoses, symptoms or medical conditions.
- Medical treatments or procedures.
- Clinical incidents or adverse events.
- Dates, times or numeric values.
- Complaints, compliments or experiences not expressed in the original feedback.
- Causes, intentions or circumstances not supported by the source comment.

#### Factual Accuracy Rules

- Preserve the original meaning of the feedback.
- Preserve relevant positive and negative observations.
- Do not exaggerate, minimize or reinterpret reported experiences.
- Do not present patient-reported concerns as verified clinical facts.
- Do not generate clinical recommendations or medical advice.
- Do not infer missing information from assumptions.
- Return only the three fields defined in the LLM output contract.

Python must reject unexpected output fields and preserve the original source data without unauthorized modifications.

The original feedback comment must remain available for traceability and human review.

### 2.6 Handling Missing Information

The system must handle missing, insufficient or ambiguous qualitative feedback without inventing information.

#### Empty Feedback Comments

If the feedback_comment field contains an empty string or only whitespace:

- Python must not call the LLM.
- Python must preserve all valid quantitative satisfaction ratings.
- Python must generate a predefined fallback result.
- The record may continue to the destination system after successful output validation.

#### Predefined Fallback Result

```json
{
  "topic": "unknown",
  "sentiment": "unknown",
  "summary": "No qualitative feedback provided."
}
```

#### Insufficient Qualitative Information

If the feedback comment contains insufficient information to determine a topic or sentiment, the LLM must use the predefined unknown category for the affected field.

Example source comment: "No comment."

Expected response:

```json
{
  "topic": "unknown",
  "sentiment": "unknown",
  "summary": "Insufficient qualitative information provided."
}
```

#### Missing Optional Input Fields

- Missing optional fields must not prevent processing.
- Missing optional information must not be inferred or invented.
- Python must preserve the absence of optional information in the final output record.

#### General Rules

- Missing required input fields must result in input rejection.
- Empty qualitative feedback must not invalidate an otherwise valid questionnaire.
- Ambiguous feedback must not result in unsupported classifications.
- The system must distinguish missing information from negative or neutral sentiment.
- All fallback results must comply with the output validation requirements.
- The system must preserve the original source record for traceability.
- A failed or invalid LLM response must not be treated as missing source information.

## 3. Output Contract

### 3.1 Destination System

The destination system represents a simulated Hospital Quality Management System responsible for receiving and storing structured anonymous patient and family feedback records.

The destination system receives:

- Original questionnaire identifiers and metadata.
- Validated quantitative satisfaction ratings.
- Original qualitative feedback comments.
- Structured topic classifications.
- Sentiment analysis results.
- Concise qualitative feedback summaries.

The purpose of the destination system is to support:

- Patient and family experience monitoring.
- Patient satisfaction analysis.
- Identification of recurring feedback topics.
- Identification of potential quality improvement opportunities.
- Traceable feedback reporting.
- Human review by hospital quality management personnel.

The destination system will be simulated using a safe mock REST API.

Only validated records that comply with the output contract may be transmitted to the destination system.

No real hospital systems, electronic health records or patient databases will be accessed.

All records used in this project contain exclusively synthetic data.

### 3.2 Request Method

The integration transmits validated feedback records to the simulated Hospital Quality Management System through a REST API.

| Parameter       | Specification                             |
| --------------- | ----------------------------------------- |
| Protocol        | HTTP for local development and testing    |
| Request method  | POST                                      |
| API endpoint    | /api/feedback                             |
| Content-Type    | application/json                          |
| Request body    | Validated JSON feedback record            |
| Authentication  | API key stored in an environment variable |
| Response format | JSON                                      |

#### Expected HTTP Response Status Codes

| Status Code | Meaning                                        |
| ----------- | ---------------------------------------------- |
| 201         | Feedback record successfully created.          |
| 400         | Invalid request or rejected feedback record.   |
| 401         | Missing or invalid authentication credentials. |
| 409         | Duplicate source record detected.              |
| 500         | Internal destination system error.             |
| 503         | Destination system temporarily unavailable.    |

#### API Communication Rules

- Python controls all destination API requests.
- Only validated output records may be transmitted.
- The LLM must not control API endpoints, authentication or request execution.
- API credentials must be stored in environment variables.
- API credentials must never be hardcoded or included in logs.
- The source_id must be used to support duplicate detection.
- Temporary API failures must be handled through limited retries with duplicate protection.
- Permanent errors must return clear error messages.
- Successful delivery must be confirmed by the destination API response.
- Request and response evidence must be recorded without exposing secrets.

### 3.3 Required Output Fields

The final output record must contain the original validated questionnaire data combined with the validated qualitative feedback transformation.

| Field                 | Description                                                                                                | Responsible Component  |
| --------------------- | ---------------------------------------------------------------------------------------------------------- | ---------------------- |
| source_id             | Unique identifier of the original questionnaire.                                                           | Python                 |
| respondent_type       | Identifies the respondent as a patient or family member.                                                   | Python                 |
| submission_date       | Original feedback submission date.                                                                         | Python                 |
| satisfaction_ratings  | Original quantitative satisfaction ratings.                                                                | Python                 |
| feedback_comment      | Original qualitative feedback comment.                                                                     | Python                 |
| topic                 | Primary qualitative feedback category.                                                                     | LLM or Python fallback |
| sentiment             | Qualitative feedback sentiment.                                                                            | LLM or Python fallback |
| summary               | Concise and factual qualitative feedback summary.                                                          | LLM or Python fallback |
| transformation_method | Indicates whether the qualitative result was generated by the LLM or the deterministic fallback mechanism. | Python                 |

#### Optional Output Fields

The following fields must be preserved if provided in the original input record:

- department
- feedback_context

If these fields are absent from the source record, they must remain absent from the final output record.

#### Output Assembly Rules

- Python must combine the original validated input data with the validated qualitative transformation.
- Original identifiers, dates, quantitative ratings and questionnaire metadata must remain unchanged.
- The original qualitative feedback comment must be preserved.
- The transformation_method field must be assigned by Python, not by the LLM.
- All required output fields must be present.
- Unexpected fields must not be included in the final output record.
- The complete output record must pass validation before transmission to the destination system.

### 3.4 Field Types and Allowed Values

| Field                 | Data Type | Allowed Values or Validation Rules                                                          |
| --------------------- | --------- | ------------------------------------------------------------------------------------------- |
| source_id             | String    | Original unique, non-empty questionnaire identifier.                                        |
| respondent_type       | String    | patient or family_member                                                                    |
| submission_date       | String    | Valid date in YYYY-MM-DD format, unchanged from the source record.                          |
| satisfaction_ratings  | Object    | All six predefined satisfaction categories with integer ratings from 1 to 5.                |
| feedback_comment      | String    | Original qualitative feedback comment, unchanged. An empty string is permitted.             |
| topic                 | String    | One of the allowed topic categories defined in Section 2.4.                                 |
| sentiment             | String    | One of the allowed sentiment categories defined in Section 2.4.                             |
| summary               | String    | Non-empty, concise and factual qualitative feedback summary or predefined fallback summary. |
| transformation_method | String    | llm or deterministic_fallback                                                               |
| department            | String    | Original non-empty hospital department name, if provided.                                   |
| feedback_context      | String    | during_hospitalization or after_discharge, if provided.                                     |

#### Output Validation Rules

- All required output fields must be present.
- All output fields must comply with their defined data types.
- All original questionnaire fields must remain unchanged.
- All six satisfaction rating categories must be present.
- Satisfaction ratings must remain integers between 1 and 5.
- Topic and sentiment values must comply with the allowed categories defined in Section 2.4.
- The summary must be a non-empty string.
- The transformation_method must reflect the actual processing method used.
- Missing optional fields must remain absent.
- Unexpected fields must not be included.
- Duplicate source records must not create additional destination records.

#### Transformation Consistency Rules

If transformation_method is llm:

- The qualitative feedback comment must contain non-whitespace text.
- The qualitative transformation must originate from a successfully validated LLM response.

If transformation_method is deterministic_fallback:

- The qualitative feedback comment must be empty or contain only whitespace.
- The topic must be unknown.
- The sentiment must be unknown.
- The summary must be "No qualitative feedback provided."

#### Rejection Rules

If the final output record violates any deterministic validation rule:

- Reject the output record.
- Return a clear error message.
- Record the validation failure.
- Do not transmit the invalid record to the destination API.

Factual accuracy and preservation of the original feedback meaning must also be assessed during testing and human review.

### 3.5 Example Valid Output

The following example demonstrates a complete output record that complies with the output contract.

```json
{
  "source_id": "FB-001",
  "respondent_type": "patient",
  "submission_date": "2026-12-14",
  "satisfaction_ratings": {
    "nursing_care": 5,
    "medical_care": 4,
    "communication": 4,
    "waiting_time": 2,
    "cleanliness": 5,
    "overall_satisfaction": 4
  },
  "feedback_comment": "The nurses were supportive, but waiting times were too long.",
  "department": "Surgery",
  "feedback_context": "after_discharge",
  "topic": "waiting_time",
  "sentiment": "mixed",
  "summary": "The feedback expresses appreciation for nursing support but dissatisfaction with long waiting times.",
  "transformation_method": "llm"
}
```

#### Reasons Why the Output Is Valid

- All required output fields are present.
- All field types comply with the output contract.
- The original questionnaire identifier is preserved.
- All quantitative satisfaction ratings remain unchanged.
- The original qualitative feedback comment is preserved.
- Optional fields are preserved from the source record.
- Topic and sentiment contain permitted category values.
- The summary preserves the meaning of the original feedback.
- The transformation_method identifies the intended processing method.
- No unexpected fields are present.

This example illustrates the expected final output structure.

Actual LLM generation, output validation and successful API delivery must be demonstrated during implementation and testing.

### 3.6 Example Rejected Output

The following example demonstrates an output record that violates the output contract.

```json
{
  "source_id": "FB-001",
  "respondent_type": "patient",
  "submission_date": "2026-12-14",
  "satisfaction_ratings": {
    "nursing_care": 5,
    "medical_care": 4,
    "communication": 4,
    "waiting_time": 5,
    "cleanliness": 5,
    "overall_satisfaction": 4
  },
  "feedback_comment": "The nurses were supportive, but waiting times were too long.",
  "department": "Surgery",
  "feedback_context": "after_discharge",
  "topic": "staff_shortage",
  "sentiment": "very_negative",
  "summary": "",
  "transformation_method": "llm"
}
```

#### Reasons for Output Rejection

- The waiting_time rating has been modified from its original value of 2 to 5.
- The topic value staff_shortage is not an allowed topic category.
- The sentiment value very_negative is not an allowed sentiment category.
- The summary field contains an empty string.

#### Expected System Behaviour

- Reject the invalid output record.
- Return clear output validation error messages.
- Record the validation failure in the error log.
- Preserve the original source record without modification.
- Do not transmit the invalid record to the destination API.
- Do not create a destination record.
- Do not report the integration as successful.

The integration must prevent invalid or unauthorized transformations from reaching the destination system.

```

```

### 3.7 Evidence and Source Traceability

After output validation, Python records an `urgent_human_review_required`
journal event and warning for the validated topic `patient_safety`, regardless
of sentiment. The event supports human quality review only. It neither
confirms an incident nor determines clinical urgency or treatment. Absence
of a flag does not establish safety. This event belongs only to logging
and evidence. The input, model response and destination schemas are unchanged.

Every successfully processed output record must be traceable to its original source questionnaire.

The source_id serves as the unique identifier linking the source record, transformation process and destination record.

#### Traceability Requirements

- Preserve the original source_id throughout the integration workflow.
- Preserve the original questionnaire data without modification.
- Retain the original qualitative feedback comment.
- Record whether the transformation was performed by the LLM or the deterministic fallback mechanism.
- Record the input validation result.
- Record the transformation validation result.
- Record the final output validation result.
- Record the destination API response.
- Prevent duplicate destination records using the source_id.

#### Required Evidence

The project must provide evidence of:

- A valid source input record.
- An invalid source input record.
- An actual generated LLM response.
- A successfully validated final output record.
- A successful destination API response.
- Validation failures and rejected records.
- Duplicate detection and API failure handling.

#### Evidence Files

The following example files support reproducibility and traceability:

- examples/input_valid.json
- examples/input_invalid.json
- examples/llm_response.json
- examples/output_record.json

Additional request, response and error evidence must be documented during implementation and testing.

#### Example Traceability Reference

| Processing Stage     | Reference                        |
| -------------------- | -------------------------------- |
| Source questionnaire | FB-001                           |
| Input validation     | FB-001                           |
| LLM transformation   | Associated with FB-001 by Python |
| Output validation    | FB-001                           |
| Destination record   | FB-001                           |

The source_id must not be sent to the LLM. Python maintains the association between the source questionnaire and its qualitative transformation.

#### Evidence and Security Rules

- Record processing outcomes and relevant timestamps.
- Record clear error messages for failed processing stages.
- Never expose API keys or authentication credentials.
- Use only synthetic feedback data.
- Do not report unsuccessful delivery as successful.
- Preserve sufficient evidence to reproduce and verify the integration.

The integration is considered successful only when a valid output record has been accepted by the destination system and the corresponding delivery evidence has been recorded.
