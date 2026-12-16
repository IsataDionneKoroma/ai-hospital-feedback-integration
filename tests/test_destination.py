"""Exercise the ASGI mock and client using synthetic contract fixtures."""

import logging
import secrets
from copy import deepcopy

import httpx
import pytest
from fastapi.testclient import TestClient

from src.input_validation import load_input
from src.integration import DestinationError, send_feedback
from src.mock_api import create_app


@pytest.fixture
def setup(monkeypatch):
    key = secrets.token_hex(16)
    monkeypatch.setenv("DESTINATION_API_KEY", key)
    monkeypatch.setenv("DESTINATION_API_URL", "http://127.0.0.1:8000/api/feedback")
    source = load_input("examples/input_valid.json")
    # Illustrative contract fixture only. No generated result.
    record = dict(deepcopy(source), topic="waiting_time", sentiment="mixed",
                  summary="Supportive nurses but long waits.", transformation_method="llm")
    return source, record, key


@pytest.fixture
def mock(setup, monkeypatch):
    app = create_app()
    with TestClient(app) as api:
        calls = []

        def post(self, url, **kwargs):
            calls.append(url)
            return api.request("POST", url, **kwargs)

        monkeypatch.setattr(httpx.Client, "post", post)
        yield api, calls


def test_creation_and_duplicate(setup, mock, caplog):
    source, record, key = setup
    api, calls = mock
    with caplog.at_level(logging.INFO):
        assert send_feedback(source, record) == {"source_id": "FB-001", "status": "created"}
        with pytest.raises(DestinationError, match="409"):
            send_feedback(source, record)
    assert api.app.state.records == {"FB-001": record}
    assert len(calls) == 2
    assert key not in caplog.text and record["feedback_comment"] not in caplog.text
    assert all(s in caplog.text for s in ("FB-001", "attempt=1", "HTTP 201", "HTTP 409"))


def test_auth(setup, mock, monkeypatch):
    source, record, _ = setup
    api, calls = mock
    assert api.request("POST", "/api/feedback", json=record).status_code == 401
    monkeypatch.setenv("DESTINATION_API_KEY", secrets.token_hex(16))
    with pytest.raises(DestinationError, match="401"):
        send_feedback(source, record)
    assert len(calls) == 1 and not api.app.state.records


@pytest.mark.parametrize("field,value", [
    ("topic", "invalid"), ("sentiment", []), ("summary", " "),
    ("feedback_comment", ""), ("transformation_method", "other"),
    ("satisfaction_ratings", {}), ("extra", True),
])
def test_invalid(setup, mock, field, value):
    source, record, key = setup
    api, calls = mock
    record[field] = value
    with pytest.raises(ValueError):
        send_feedback(source, record)
    assert not calls
    response = api.request("POST", "/api/feedback", json=record, headers={"X-API-Key": key})
    assert response.status_code == 400 and not api.app.state.records


def test_changed_rating(setup, mock):
    source, record, _ = setup
    record["satisfaction_ratings"]["waiting_time"] = 5
    with pytest.raises(ValueError, match="changed"):
        send_feedback(source, record)
    assert not mock[1]


def test_fallback_fixture(setup, mock):
    source, record, _ = setup
    source["feedback_comment"] = " "
    record.update(feedback_comment=" ", transformation_method="deterministic_fallback",
                  topic="unknown", sentiment="unknown", summary="No qualitative feedback provided.")
    assert send_feedback(source, record)["status"] == "created"


@pytest.mark.parametrize("failures", [2, 3])
def test_retry(setup, mock, failures):
    api, calls = mock
    api.app.state.failures_left = failures
    if failures == 2:
        assert send_feedback(*setup[:2])["status"] == "created"
        assert len(api.app.state.records) == 1
    else:
        with pytest.raises(DestinationError, match="3 attempts"):
            send_feedback(*setup[:2])
        assert not api.app.state.records
    assert len(calls) == 3


def test_lost_confirmation(setup, mock, monkeypatch):
    api, calls = mock
    original = httpx.Client.post

    def lose_first(*args, **kwargs):
        response = original(*args, **kwargs)
        if len(calls) == 1:
            raise httpx.ReadTimeout("lost")
        return response

    monkeypatch.setattr(httpx.Client, "post", lose_first)
    with pytest.raises(DestinationError, match="409"):
        send_feedback(*setup[:2])
    assert len(calls) == 2 and len(api.app.state.records) == 1


@pytest.mark.parametrize("body", [b"{", b"{}", b'{"status":"created","source_id":"wrong"}',
                                  b'{"status":"duplicate","source_id":"FB-001"}'])
def test_bad_receipt(setup, monkeypatch, body):
    response = httpx.Response(201, content=body, headers={"Content-Type": "application/json"})
    monkeypatch.setattr(httpx.Client, "post", lambda *a, **kw: response)
    with pytest.raises(DestinationError, match="Invalid"):
        send_feedback(*setup[:2])


@pytest.mark.parametrize("name", ["DESTINATION_API_KEY", "DESTINATION_API_URL"])
def test_missing_config(setup, mock, monkeypatch, name):
    monkeypatch.delenv(name)
    with pytest.raises(DestinationError, match=name):
        send_feedback(*setup[:2])
    assert not mock[1]


@pytest.mark.parametrize("sequence", [
    (500, 201), (500, 500, 500), (503, 500, 503),
    ("connect", 201), ("read", "read", "read"), (400,), (401,), (409,),
])
def test_destination_resilience(setup, monkeypatch, sequence, caplog):
    source, record, key = setup
    calls, audit = [], []
    statuses = {201: "created", 400: "invalid", 401: "unauthorized",
                409: "duplicate", 500: "error", 503: "unavailable"}

    def post(client, url, **kwargs):
        code = sequence[len(calls)]
        calls.append(kwargs["content"])
        if code == "connect":
            raise httpx.ConnectTimeout(key)
        if code == "read":
            raise httpx.ReadTimeout(key)
        return httpx.Response(code, json={"status": statuses[code],
                                          "source_id": None if code in (400, 401) else "FB-001"})

    def capture(event, **details):
        audit.append((event, details))

    monkeypatch.setattr(httpx.Client, "post", post)
    if sequence[-1] == 201:
        assert send_feedback(source, record, audit=capture)["status"] == "created"
    else:
        with pytest.raises(DestinationError) as error:
            send_feedback(source, record, audit=capture)
        assert error.value.code == {400: "DESTINATION_REJECTED", 401: "DESTINATION_AUTH_FAILED",
                                    409: "DUPLICATE_SOURCE"}.get(sequence[-1], "DESTINATION_RETRY_EXHAUSTED")
    assert len(calls) == len(sequence) and len(set(calls)) == 1
    if sequence[0] in ("read", "connect"):
        assert audit[1][1]["error_code"] == "DESTINATION_TIMEOUT"
    assert key not in caplog.text and key not in str(audit)


@pytest.mark.parametrize("status,body", [
    (201, {"status": "created", "source_id": "FB-001", "extra": True}),
    (200, {"status": "created", "source_id": "FB-001"}),
    (409, {"status": "duplicate", "source_id": "wrong"}),
    (409, {"status": "created", "source_id": "FB-001"}),
])
def test_unverified_receipts(setup, monkeypatch, status, body):
    calls = []

    def post(*args, **kwargs):
        calls.append(status)
        return httpx.Response(status, json=body)

    monkeypatch.setattr(httpx.Client, "post", post)
    with pytest.raises(DestinationError) as error:
        send_feedback(*setup[:2])
    assert error.value.code == "DESTINATION_RECEIPT_INVALID"
    assert calls == [status]
