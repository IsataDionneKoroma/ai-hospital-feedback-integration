"""Load and validate one synthetic questionnaire without changing its data."""

import json
import logging
from datetime import date, datetime, timezone
from pathlib import Path

LOGGER = logging.getLogger(__name__)
REQUIRED = ("source_id", "respondent_type", "submission_date",
            "satisfaction_ratings", "feedback_comment")
OPTIONAL = ("department", "feedback_context")
CATEGORIES = ("nursing_care", "medical_care", "communication",
              "waiting_time", "cleanliness", "overall_satisfaction")


class InputError(ValueError):
    """A source file or questionnaire failed validation."""


def _reject(message):
    LOGGER.error("%s %s", datetime.now(timezone.utc).isoformat(), message)
    raise InputError(message)


def _unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        _reject("Duplicate JSON field name")
    return result


def load_input(path: str | Path) -> dict:
    """Read UTF-8 JSON and return only a validated questionnaire."""
    try:
        record = json.loads(Path(path).read_text(encoding="utf-8"),
                            object_pairs_hook=_unique_object)
    except FileNotFoundError:
        _reject("Input file not found")
    except OSError:
        _reject("Cannot read input file")
    except UnicodeDecodeError:
        _reject("Input must be UTF-8")
    except json.JSONDecodeError as error:
        _reject(f"Invalid JSON at line {error.lineno}, column {error.colno}")
    return validate_input(record)


def _rating_errors(ratings):
    if not isinstance(ratings, dict):
        return ["satisfaction_ratings must be an object"]
    errors = []
    if ratings.keys() - set(CATEGORIES):
        errors.append("Unexpected satisfaction_ratings category")
    for key in CATEGORIES:
        field = f"satisfaction_ratings.{key}"
        if key not in ratings:
            errors.append(f"Missing {field}")
        elif type(ratings[key]) is not int:
            errors.append(f"{field} must be an integer")
        elif not 1 <= ratings[key] <= 5:
            errors.append(f"{field} must be between 1 and 5")
    return errors


def validate_input(record: object) -> dict:
    """Check a single record. The workflow checks historical uniqueness."""
    if not isinstance(record, dict):
        _reject("Expected one JSON object per file")

    errors = [f"Missing {key}" for key in REQUIRED if key not in record]
    if record.keys() - set(REQUIRED + OPTIONAL):
        errors.append("Unexpected input field")

    for key in REQUIRED + OPTIONAL:
        if key not in record:
            continue
        value = record[key]
        if key == "satisfaction_ratings":
            errors.extend(_rating_errors(value))
        elif not isinstance(value, str):
            errors.append(f"{key} must be a string")
        elif key in ("source_id", "department") and not value.strip():
            errors.append(f"{key} cannot be blank")
        elif key == "respondent_type" and value not in ("patient", "family_member"):
            errors.append("respondent_type must be patient or family_member")
        elif key == "feedback_context" and value not in (
            "during_hospitalization", "after_discharge"
        ):
            errors.append("feedback_context must be during_hospitalization or after_discharge")
        elif key == "submission_date":
            try:
                parsed = date.fromisoformat(value)
                if parsed.isoformat() != value:
                    raise ValueError
            except ValueError:
                errors.append("submission_date must be a valid YYYY-MM-DD date")

    identifier = record.get("source_id")
    reference = ascii(identifier) if isinstance(identifier, str) and identifier.strip() else "unavailable"
    if errors:
        _reject(f"Input rejected (source_id={reference}): " + "; ".join(errors))
    LOGGER.info("%s Input validated (source_id=%s)", datetime.now(timezone.utc).isoformat(), reference)
    return record
