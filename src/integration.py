"""Deliver validated synthetic output to the local quality management mock."""

import argparse
import json
import logging
import os
import re
import time
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

try:
    import fcntl
except ImportError:
    fcntl = None

import httpx

from .input_validation import InputError, _unique_object, load_input, validate_input
from .llm_transform import TransformationError, transform_feedback
from .output_validation import InvalidModelJSON, validate_llm_response, validate_output

LOG = logging.getLogger(__name__)
STATUSES = {201: "created", 400: "invalid", 401: "unauthorized",
            409: "duplicate", 500: "error", 503: "unavailable"}


class DestinationError(Exception):
    """Delivery could not be confirmed."""

    def __init__(self, message, code="DESTINATION_CONFIGURATION_INVALID"):
        super().__init__(message)
        self.code = code


class HistoryError(ValueError):
    """Journal integrity or locking could not be established."""


class ExportError(OSError):
    """A confirmed delivery needs a local evidence repair."""


def _check_receipt(code, body, identifier):
    expected = None if code in (400, 401) else identifier
    if (type(code) is not int or code not in STATUSES
            or body != {"status": STATUSES[code], "source_id": expected}):
        raise DestinationError("Invalid destination receipt", "DESTINATION_RECEIPT_INVALID")


def _configuration():
    key = os.getenv("DESTINATION_API_KEY", "")
    if not key.strip() or not key.isascii() or not key.isprintable() or key != key.strip():
        raise DestinationError("Missing or invalid DESTINATION_API_KEY")
    url = os.getenv("DESTINATION_API_URL", "")
    match = re.fullmatch(r"http://(127\.0\.0\.1|localhost)(?::([0-9]{1,5}))?(?:/api/feedback)?/?", url)
    if not match or not 1 <= int(match[2] or 80) <= 65535:
        raise DestinationError("Invalid or missing local DESTINATION_API_URL")
    return url.rstrip("/").removesuffix("/api/feedback") + "/api/feedback", key


def _receipt(response, identifier):
    code = response.status_code
    try:
        body = json.loads(response.content, object_pairs_hook=_unique_object)
    except (ValueError, RecursionError):
        raise DestinationError("Invalid response JSON", "DESTINATION_RECEIPT_INVALID") from None
    if response.headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
        raise DestinationError("Invalid response media type", "DESTINATION_RECEIPT_INVALID")
    _check_receipt(code, body, identifier)
    return body


def send_feedback(source, record, *, audit=None):
    """Require the independent source questionnaire for integrity checks."""
    reference = "unvalidated"

    def evidence(message, level=logging.INFO):
        LOG.log(level, "%s source_id=%s %s", datetime.now(timezone.utc).isoformat(),
                reference, message)

    try:
        validate_input(source)
        reference = ascii(source["source_id"])
        if validate_output(record) != source:
            raise ValueError("Source questionnaire changed")
        url, key = _configuration()
        payload = json.dumps(record, allow_nan=False).encode()
        headers = {"X-API-Key": key, "Content-Type": "application/json"}
        with httpx.Client(timeout=5, trust_env=False, follow_redirects=False) as client:
            for attempt in range(1, 4):
                evidence(f"POST /api/feedback attempt={attempt}")
                if audit:
                    audit("request", attempt=attempt, method="POST", path="/api/feedback")
                try:
                    response = client.post(url, content=payload, headers=headers)
                except httpx.TransportError as error:
                    timeout = isinstance(error, httpx.TimeoutException)
                    evidence("Destination timeout" if timeout else "Transport failure", logging.WARNING)
                    if audit:
                        audit("transport_failure", attempt=attempt,
                              error_code="DESTINATION_TIMEOUT" if timeout else "DESTINATION_TRANSPORT")
                else:
                    code = response.status_code
                    evidence(f"HTTP {code}")
                    try:
                        receipt = _receipt(response, source["source_id"])
                    except DestinationError:
                        if audit:
                            audit("invalid_receipt", attempt=attempt, code=code)
                        raise
                    if audit:
                        audit("response", attempt=attempt, code=code, receipt=receipt)
                    if code == 201:
                        evidence("Creation confirmed")
                        return receipt
                    if code not in (500, 503):
                        codes = {400: "DESTINATION_REJECTED", 401: "DESTINATION_AUTH_FAILED",
                                 409: "DUPLICATE_SOURCE"}
                        raise DestinationError(f"HTTP {code} {STATUSES[code]}", codes[code])
                    evidence("Temporary failure", logging.WARNING)
                if attempt < 3:
                    time.sleep(0.1 * attempt)
        raise DestinationError("Delivery unconfirmed after 3 attempts",
                               "DESTINATION_RETRY_EXHAUSTED")
    except (DestinationError, ValueError) as error:
        evidence(str(error), logging.ERROR)
        raise


@dataclass
class History:
    record: dict | None = None
    response_code: int | None = None
    flagged: bool = False
    attempt: int | None = None


def _replay(state, event, identifier):
    kind = event["event"]
    if kind == "failed":
        return
    if not isinstance(identifier, str) or not identifier.strip() or state.response_code:
        raise ValueError
    if kind == "validated_output":
        record = event["record"]
        if validate_output(record)["source_id"] != identifier:
            raise ValueError
        if state.record is not None and state.record != record:
            raise ValueError
        state.record = record
        state.attempt = None
    elif kind == "urgent_human_review_required":
        if not state.record or state.record["topic"] != "patient_safety" or state.flagged:
            raise ValueError
        state.flagged = True
    elif kind == "request":
        attempt = event["attempt"]
        if (not state.record or event["path"] != "/api/feedback" or event["method"] != "POST"
                or type(attempt) is not int or not 1 <= attempt <= 3):
            raise ValueError
        state.attempt = attempt
    elif kind in ("response", "invalid_receipt", "transport_failure"):
        if state.attempt is None or event["attempt"] != state.attempt:
            raise ValueError
        state.attempt = None
        if kind == "response":
            _check_receipt(event["code"], event["receipt"], identifier)
            if event["code"] in (201, 409):
                state.response_code = event["code"]
    elif kind not in ("input_validated", "transformation_validated", "previous_output_found"):
        raise ValueError


def _read_history(journal):
    """Validate the entire append-only journal before writing or contacting a provider."""
    states = {}
    journal.seek(0)
    try:
        for line in journal:
            if not line.endswith("\n"):
                raise ValueError
            event = json.loads(line, object_pairs_hook=_unique_object)
            if datetime.fromisoformat(event["utc"]).tzinfo is None:
                raise ValueError
            identifier = event["source_id"]
            _replay(states.setdefault(identifier, History()), event, identifier)
    except (KeyError, TypeError, ValueError, RecursionError, DestinationError):
        raise HistoryError("HISTORY_INVALID: Check the journal before retrying. No request sent.") from None
    return states


def _save_examples(record):
    """Replace each file atomically. Both can be rebuilt from the verified journal."""
    if record["transformation_method"] != "llm":
        return
    examples = Path("examples")
    result = {key: record[key] for key in ("topic", "sentiment", "summary")}
    try:
        examples.mkdir(exist_ok=True)
        for name, data in (("llm_response", result), ("output_record", record)):
            with NamedTemporaryFile("w", dir=examples, encoding="utf-8", delete=False) as tmp:
                try:
                    json.dump(data, tmp, indent=2, ensure_ascii=False)
                    tmp.write("\n")
                    tmp.flush()
                    os.fsync(tmp.fileno())
                    os.replace(tmp.name, examples / f"{name}.json")
                finally:
                    Path(tmp.name).unlink(missing_ok=True)
    except (OSError, UnicodeError):
        raise ExportError("Delivery confirmed. Example export failed. Use --recover-examples.") from None


def _failure(stage, error):
    """Only application-defined diagnostics may enter the journal."""
    if isinstance(error, DestinationError):
        return error.code, str(error)
    if isinstance(error, ExportError):
        return "EVIDENCE_EXPORT_FAILED", str(error)
    if isinstance(error, InputError):
        return "INPUT_VALIDATION_FAILED", str(error)
    if isinstance(error, InvalidModelJSON):
        return "LLM_INVALID_JSON", "The model response is not valid JSON."
    if isinstance(error, TransformationError):
        if str(error) == "Missing or invalid OPENAI_API_KEY":
            return "LLM_CONFIGURATION_INVALID", "Missing or invalid OPENAI_API_KEY"
        return "LLM_REQUEST_FAILED", "The model request failed or was incomplete."
    if isinstance(error, OSError):
        return "FILE_ERROR", "File operation failed. Verify the journal before retrying."
    if stage == "transformation":
        return "LLM_SCHEMA_INVALID", "Expected only a valid topic, sentiment and nonblank summary."
    return "OUTPUT_VALIDATION_FAILED", "Check output fields and original questionnaire integrity."


def _lock(journal):
    if fcntl is None:
        raise HistoryError("LOCK_UNAVAILABLE: POSIX file locking requires macOS or Linux.")
    try:
        fcntl.flock(journal, fcntl.LOCK_EX)
    except OSError:
        raise HistoryError("LOCK_UNAVAILABLE: Cannot lock the journal. No request sent.") from None


def run_workflow(path, *, recover_examples=False):
    """Serialize transformations and evidence repair within one project root."""
    history = Path("evidence/workflow.jsonl")
    history.parent.mkdir(exist_ok=True)
    with history.open("a+", encoding="utf-8") as journal:
        _lock(journal)
        states = _read_history(journal)
        identifier = None

        def audit(event, **details):
            entry = dict(utc=datetime.now(timezone.utc).isoformat(),
                         source_id=identifier, event=event, **details)
            journal.write(json.dumps(entry) + "\n")
            journal.flush()
            os.fsync(journal.fileno())

        stage = "input"
        try:
            source = load_input(path)
            identifier = source["source_id"]
            state = states.get(identifier, History())
            record = state.record
            stage = "history"
            if recover_examples:
                if (state.response_code != 201 or record["transformation_method"] != "llm"
                        or validate_output(record) != source):
                    raise HistoryError("Recovery requires a matching confirmed model-based delivery.")
                _save_examples(record)
                return {"event": "examples_recovered", "source_id": identifier}
            if state.response_code:
                raise DestinationError("Duplicate source_id blocked before transformation",
                                       "DUPLICATE_SOURCE")
            audit("input_validated")
            stage = "configuration"
            _configuration()
            if record is None:
                stage = "transformation"
                method = "llm" if source["feedback_comment"].strip() else "deterministic_fallback"
                result = transform_feedback(deepcopy(source))
                validate_llm_response(json.dumps(result))
                audit("transformation_validated", method=method)
                record = dict(source, **result, transformation_method=method)
            else:
                audit("previous_output_found")

            stage = "output"
            if validate_output(record) != source:
                raise ValueError("Source differs from previous validated output")
            audit("validated_output", record=record)
            if record["topic"] == "patient_safety" and not state.flagged:
                audit("urgent_human_review_required")
                LOG.warning("urgent_human_review_required source_id=%s", ascii(identifier))
            stage = "delivery"
            receipt = send_feedback(source, record, audit=audit)
            stage = "example_export"
            _save_examples(record)
            return receipt
        except HistoryError:
            raise
        except (ValueError, DestinationError, TransformationError, OSError) as error:
            code, reason = _failure(stage, error)
            LOG.error("%s %s %s", stage, code, reason)
            if not isinstance(error, OSError) or isinstance(error, ExportError):
                audit("failed", stage=stage, error_code=code, reason=reason)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("questionnaire", type=Path)
    parser.add_argument("--recover-examples", action="store_true",
                        help="Rebuild example files from confirmed history without network requests")
    args = parser.parse_args()
    try:
        receipt = run_workflow(args.questionnaire, recover_examples=args.recover_examples)
    except TransformationError as error:
        code, reason = _failure("transformation", error)
        parser.exit(1, f"Workflow stopped: {code} {reason}\n")
    except (ValueError, DestinationError, ExportError) as error:
        parser.exit(1, f"Workflow stopped: {error}\n")
    except OSError:
        parser.exit(1, "File operation failed. Check workflow history before retrying.\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
