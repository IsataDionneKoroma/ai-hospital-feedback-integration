"""Shared checks for outgoing records and incoming mock requests."""

import json

from .input_validation import _unique_object, validate_input

FIELDS = {"topic", "sentiment", "summary", "transformation_method"}
TOPICS = (
    "nursing_care", "medical_care", "communication", "waiting_time", "cleanliness",
    "dignity_and_respect", "patient_safety", "hospital_facilities",
    "discharge_process", "other", "unknown",
)
SENTIMENTS = ("positive", "negative", "neutral", "mixed", "unknown")


def _check_qualitative_fields(record):
    if record["topic"] not in TOPICS or record["sentiment"] not in SENTIMENTS:
        raise ValueError("Invalid topic or sentiment")
    if not isinstance(record["summary"], str) or not record["summary"].strip():
        raise ValueError("Invalid summary")


class InvalidModelJSON(ValueError):
    """The response cannot be read as one unambiguous JSON document."""


def validate_llm_response(content):
    """Parse strict model JSON without accepting duplicate or extra fields."""
    if not isinstance(content, str):
        raise ValueError("Expected model JSON text")
    try:
        result = json.loads(content, object_pairs_hook=_unique_object)
    except (ValueError, RecursionError):
        raise InvalidModelJSON("Invalid model JSON") from None
    if not isinstance(result, dict) or set(result) != FIELDS - {"transformation_method"}:
        raise ValueError("Expected exactly topic, sentiment and summary")
    _check_qualitative_fields(result)
    return result


def validate_output(record):
    """Return the questionnaire portion after validating the entire record."""
    if not isinstance(record, dict) or not FIELDS.issubset(record):
        raise ValueError("Incomplete destination record")
    original = validate_input({k: v for k, v in record.items() if k not in FIELDS})
    _check_qualitative_fields(record)
    if original["feedback_comment"].strip():
        if record["transformation_method"] != "llm":
            raise ValueError("Incorrect transformation method")
    elif (record["transformation_method"], record["topic"], record["sentiment"],
          record["summary"]) != ("deterministic_fallback", "unknown", "unknown",
                                 "No qualitative feedback provided."):
        raise ValueError("Invalid fallback record")
    return original
