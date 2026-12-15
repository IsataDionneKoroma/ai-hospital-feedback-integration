"""Deliver validated synthetic output to the local quality management mock."""

import json
import logging
import os
import re
import time
from datetime import datetime, timezone

import httpx

from .input_validation import _unique_object, validate_input
from .output_validation import validate_output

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


def send_feedback(source, record):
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
                try:
                    response = client.post(url, content=payload, headers=headers)
                except httpx.TransportError:
                    evidence("Transport failure", logging.WARNING)
                else:
                    code = response.status_code
                    evidence(f"HTTP {code}")
                    receipt = _receipt(response, source["source_id"])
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
