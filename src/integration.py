"""Deliver validated synthetic output to the local quality management mock."""

import argparse
import fcntl
import json
import logging
import os
import re
import time
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path

import httpx

from .input_validation import InputError, _unique_object, load_input, validate_input
from .llm_transform import TransformationError, transform_feedback
from .output_validation import validate_llm_response, validate_output

LOG = logging.getLogger(__name__)
STATUSES = {201: "created", 400: "invalid", 401: "unauthorized",
            409: "duplicate", 500: "error", 503: "unavailable"}


class DestinationError(Exception):
    """Delivery could not be confirmed."""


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
    except ValueError:
        raise DestinationError("Invalid response JSON") from None
    expected = None if code in (400, 401) else identifier
    if (response.headers.get("content-type", "").split(";")[0] != "application/json"
            or code not in STATUSES
            or body != {"status": STATUSES[code], "source_id": expected}):
        raise DestinationError("Invalid destination receipt")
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
                except httpx.TransportError:
                    evidence("Transport failure", logging.WARNING)
                    if audit:
                        audit("transport_failure", attempt=attempt)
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
                        raise DestinationError(f"HTTP {code} {STATUSES[code]}")
                    evidence("Temporary failure", logging.WARNING)
                if attempt < 3:
                    time.sleep(0.1 * attempt)
        raise DestinationError("Delivery unconfirmed after 3 attempts")
    except (DestinationError, ValueError) as error:
        evidence(str(error), logging.ERROR)
        raise


def _previous_record(journal, identifier):
    """Read only this workflow's history. Never infer delivery from a fixture."""
    journal.seek(0)
    pending = None
    for line in journal:
        event = json.loads(line, object_pairs_hook=_unique_object)
        if not isinstance(event, dict) or "source_id" not in event or "event" not in event:
            raise ValueError("Invalid execution history")
        if event["source_id"] != identifier:
            continue
        if event["event"] == "validated_output":
            pending = event.get("record")
            if not isinstance(pending, dict):
                raise ValueError("Missing validated output in history")
        if event["event"] == "response":
            if event.get("code") not in STATUSES:
                raise ValueError("Missing or invalid response code in history")
            if event["code"] in (201, 409):
                raise DestinationError("Duplicate source_id blocked before transformation")
    return pending


def _save_examples(record):
    """Export the corresponding pair only for a confirmed model-based delivery."""
    if record["transformation_method"] != "llm":
        return
    examples = Path("examples")
    examples.mkdir(exist_ok=True)
    result = {key: record[key] for key in ("topic", "sentiment", "summary")}
    for name, data in (("llm_response", result), ("output_record", record)):
        (examples / f"{name}.json").write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )


def run_workflow(path):
    """Run from the project root. Serialize runs across local CLI processes."""
    history = Path("evidence/workflow.jsonl")
    history.parent.mkdir(exist_ok=True)
    with history.open("a+", encoding="utf-8") as journal:
        fcntl.flock(journal, fcntl.LOCK_EX)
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
            stage = "history"
            record = _previous_record(journal, identifier)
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
            stage = "delivery"
            receipt = send_feedback(source, record, audit=audit)
            stage = "example_export"
            _save_examples(record)
            return receipt
        except (ValueError, DestinationError, TransformationError, OSError) as error:
            # Never persist arbitrary exception bodies, headers or credentials.
            if stage != "history" or isinstance(error, DestinationError):
                reason = type(error).__name__
                if isinstance(error, (DestinationError, TransformationError, InputError)):
                    reason = str(error)
                audit("failed", stage=stage, reason=reason)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("questionnaire", type=Path)
    args = parser.parse_args()
    try:
        receipt = run_workflow(args.questionnaire)
    except (ValueError, DestinationError, TransformationError) as error:
        parser.exit(1, f"Workflow stopped: {error}\n")
    except OSError:
        parser.exit(1, "File operation failed. Check workflow history before retrying.\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
