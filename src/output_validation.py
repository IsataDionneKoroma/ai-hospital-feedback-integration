"""Shared checks for outgoing records and incoming mock requests."""

from .input_validation import validate_input

FIELDS = {"topic", "sentiment", "summary", "transformation_method"}
TOPICS = (
    "nursing_care", "medical_care", "communication", "waiting_time", "cleanliness",
    "dignity_and_respect", "patient_safety", "hospital_facilities",
    "discharge_process", "other", "unknown",
)
SENTIMENTS = ("positive", "negative", "neutral", "mixed", "unknown")


def validate_output(record):
    """Return the questionnaire portion after validating the entire record."""
    if not isinstance(record, dict) or not FIELDS.issubset(record):
        raise ValueError("Incomplete destination record")
    original = validate_input({k: v for k, v in record.items() if k not in FIELDS})
    if record["topic"] not in TOPICS or record["sentiment"] not in SENTIMENTS:
        raise ValueError("Invalid topic or sentiment")
    if not isinstance(record["summary"], str) or not record["summary"].strip():
        raise ValueError("Invalid summary")
    if original["feedback_comment"].strip():
        if record["transformation_method"] != "llm":
            raise ValueError("Incorrect transformation method")
    elif (record["transformation_method"], record["topic"], record["sentiment"],
          record["summary"]) != ("deterministic_fallback", "unknown", "unknown",
                                 "No qualitative feedback provided."):
        raise ValueError("Invalid fallback record")
    return original
