"""Offline workflow tests. All generated files stay in pytest's temporary directory."""

import json
import secrets
import sys
from pathlib import Path
from unittest.mock import Mock

import httpx
import pytest
from fastapi.testclient import TestClient

from src import integration, llm_transform
from src.input_validation import InputError
from src.mock_api import create_app

ROOT = Path(__file__).resolve().parents[1]
VALID = ROOT / "examples/input_valid.json"
INVALID = ROOT / "examples/input_invalid.json"
HISTORY = Path("evidence/workflow.jsonl")


def events():
    return [json.loads(line) for line in HISTORY.read_text().splitlines()]


@pytest.fixture
def workflow(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(llm_transform, "OpenAI", Mock(side_effect=AssertionError("offline")))
    key = secrets.token_hex(24)
    monkeypatch.setenv("DESTINATION_API_KEY", key)
    monkeypatch.setenv("DESTINATION_API_URL", "http://127.0.0.1:8000")
    reported = json.loads((ROOT / "evidence/day3_prompt_results.json").read_text())
    model = Mock(return_value=reported["tests"][0]["result"])
    monkeypatch.setattr(integration, "transform_feedback", model)
    with TestClient(create_app()) as api:
        def post(client, url, **kwargs):
            return api.request("POST", url, **kwargs)

        monkeypatch.setattr(httpx.Client, "post", post)
        yield model, api.app.state, key


def test_cli_and_persistent_duplicate(workflow, monkeypatch, capsys):
    model, state, key = workflow
    monkeypatch.setattr(sys, "argv", ["integration", str(VALID)])
    integration.main()
    receipt = json.loads(capsys.readouterr().out)
    assert receipt == {"source_id": "FB-001", "status": "created"}
    original = json.loads(VALID.read_text())
    record = dict(original, **model.return_value, transformation_method="llm")
    assert state.records == {"FB-001": record}
    assert json.loads(Path("examples/output_record.json").read_text()) == record
    assert json.loads(Path("examples/llm_response.json").read_text()) == model.return_value
    assert events()[-1]["receipt"] == receipt
    assert all(e["source_id"] == "FB-001" for e in events())
    state.records.clear()  # Simulate restarting the in-memory destination.
    with pytest.raises(integration.DestinationError, match="Duplicate"):
        integration.run_workflow(VALID)
    model.assert_called_once_with(original)
    assert not state.records
    assert key not in HISTORY.read_text()


def test_invalid_input(workflow):
    model, state, _ = workflow
    with pytest.raises(InputError):
        integration.run_workflow(INVALID)
    model.assert_not_called()
    assert events()[-1]["stage"] == "input"
    assert not state.records


@pytest.mark.parametrize("comment", ["", " \t "])
def test_actual_fallback(workflow, monkeypatch, comment):
    monkeypatch.setattr(integration, "transform_feedback", llm_transform.transform_feedback)
    source = json.loads(VALID.read_text())
    source["feedback_comment"] = comment
    del source["department"], source["feedback_context"]
    Path("blank.json").write_text(json.dumps(source))
    integration.run_workflow("blank.json")
    assert workflow[1].records["FB-001"] == dict(
        source, topic="unknown", sentiment="unknown",
        summary="No qualitative feedback provided.",
        transformation_method="deterministic_fallback")
    assert not Path("examples/llm_response.json").exists()


@pytest.mark.parametrize("failure", ["missing", "extra", "category", "provider"])
def test_transformation_rejected(workflow, failure):
    model, state, _ = workflow
    if failure == "missing":
        del model.return_value["summary"]
    elif failure == "extra":
        model.return_value["source_id"] = "FB-001"
    elif failure == "category":
        model.return_value["topic"] = "staff_shortage"
    else:
        model.side_effect = llm_transform.TransformationError("OpenAI request failed")
    with pytest.raises((ValueError, llm_transform.TransformationError)):
        integration.run_workflow(VALID)
    assert not state.records
    assert events()[-1]["stage"] == "transformation"
    assert not any(e["event"] == "request" for e in events())


def test_resume_and_changed_input(workflow, monkeypatch):
    model, state, _ = workflow
    state.failures_left = 3
    monkeypatch.setattr(integration.time, "sleep", lambda _: None)
    with pytest.raises(integration.DestinationError, match="3 attempts"):
        integration.run_workflow(VALID)
    assert not state.records and not Path("examples/output_record.json").exists()
    changed = json.loads(VALID.read_text())
    changed["satisfaction_ratings"]["waiting_time"] = 5
    Path("changed.json").write_text(json.dumps(changed))
    with pytest.raises(ValueError, match="differs"):
        integration.run_workflow("changed.json")
    assert not state.records
    integration.run_workflow(VALID)
    assert [e["code"] for e in events() if "code" in e] == [503, 503, 503, 201]
    model.assert_called_once()


def test_duplicate_at_destination(workflow):
    model, state, _ = workflow
    state.records["FB-001"] = dict(json.loads(VALID.read_text()), **model.return_value,
                                   transformation_method="llm")
    with pytest.raises(integration.DestinationError, match="409"):
        integration.run_workflow(VALID)
    with pytest.raises(integration.DestinationError, match="Duplicate"):
        integration.run_workflow(VALID)
    model.assert_called_once()
    assert not Path("examples/output_record.json").exists()


def test_corrupt_history_blocks_model(workflow):
    HISTORY.parent.mkdir()
    HISTORY.write_text("{")
    with pytest.raises(ValueError):
        integration.run_workflow(VALID)
    workflow[0].assert_not_called()
    assert HISTORY.read_text() == "{"


def test_comment_only_through_coordinator(workflow, monkeypatch):
    from unittest.mock import MagicMock

    model, state, _ = workflow
    monkeypatch.setattr(integration, "transform_feedback", llm_transform.transform_feedback)
    monkeypatch.setenv("OPENAI_API_KEY", secrets.token_hex(24))
    sdk = MagicMock()
    monkeypatch.setattr(llm_transform, "OpenAI", sdk)
    create = sdk.return_value.__enter__.return_value.chat.completions.create
    message = Mock(content=json.dumps(model.return_value), refusal=None)
    create.return_value.choices = [Mock(message=message, finish_reason="stop")]
    integration.run_workflow(VALID)
    create.assert_called_once()
    system, user = create.call_args.kwargs["messages"]
    assert system["role"] == "system"
    assert json.loads(user["content"]) == {
        "feedback_comment": json.loads(VALID.read_text())["feedback_comment"]
    }
    assert state.records["FB-001"]["summary"] == model.return_value["summary"]


def test_no_model_if_destination_unconfigured(workflow, monkeypatch):
    monkeypatch.delenv("DESTINATION_API_KEY")
    with pytest.raises(integration.DestinationError, match="DESTINATION_API_KEY"):
        integration.run_workflow(VALID)
    workflow[0].assert_not_called()
    assert events()[-1]["stage"] == "configuration"


@pytest.mark.parametrize("scenario,expected,counts", [
    ("missing_input_field", "INPUT_VALIDATION_FAILED", (0, 0)),
    ("invalid_input_type", "INPUT_VALIDATION_FAILED", (0, 0)),
    ("invalid_llm_json", "LLM_INVALID_JSON", (1, 0)),
    ("missing_llm_field", "LLM_SCHEMA_INVALID", (1, 0)),
    ("destination_failure", "DESTINATION_RETRY_EXHAUSTED", (1, 3)),
    ("duplicate_source", "DUPLICATE_SOURCE", (0, 0)),
])
def test_mandatory_failure(workflow, monkeypatch, scenario, expected, counts, record_property):
    """Collect actual sanitized observations for the Day 4 evidence report."""
    from unittest.mock import MagicMock

    model, state, key = workflow
    source = dict(json.loads(VALID.read_text()), source_id="DAY4-TEST")
    result = model.return_value.copy()
    if scenario == "missing_input_field":
        del source["feedback_comment"]
    elif scenario == "invalid_input_type":
        source["satisfaction_ratings"]["communication"] = True
    elif scenario == "missing_llm_field":
        del result["summary"]
    elif scenario == "destination_failure":
        state.failures_left = 3
    path = Path("case.json")
    path.write_text(json.dumps(source))
    if scenario == "duplicate_source":
        integration.run_workflow(path)
    before = events() if HISTORY.exists() else []
    existing = len(state.records)
    monkeypatch.setattr(integration, "transform_feedback", llm_transform.transform_feedback)
    monkeypatch.setenv("OPENAI_API_KEY", secrets.token_hex(24))
    sdk = MagicMock()
    monkeypatch.setattr(llm_transform, "OpenAI", sdk)
    create = sdk.return_value.__enter__.return_value.chat.completions.create
    raw = "{" if scenario == "invalid_llm_json" else json.dumps(result)
    message = Mock(content=raw, refusal=None)
    create.return_value.choices = [Mock(message=message, finish_reason="stop")]
    with pytest.raises((ValueError, integration.DestinationError)):
        integration.run_workflow(path)
    observed = events()[len(before):]
    last = observed[-1]
    attempts = sum(e["event"] == "request" for e in observed)
    assert (create.call_count, attempts) == counts
    assert last["event"] == "failed" and last["error_code"] == expected
    assert len(state.records) == existing
    assert key not in HISTORY.read_text()
    responses = [e["code"] for e in observed if e["event"] == "response"]
    assert 201 not in responses
    record_property("day4", json.dumps(dict(
        scenario=scenario, utc=last["utc"], stage=last["stage"],
        error_code=last["error_code"], reason=last["reason"],
        simulated_model_calls=create.call_count, destination_attempts=attempts,
        mock_http_statuses=responses, new_records=len(state.records) - existing,
    )))


@pytest.mark.parametrize("sentiment", ["positive", "negative", "neutral", "mixed", "unknown"])
def test_review_once_even_on_recovery(workflow, sentiment, caplog):
    model, state, _ = workflow
    model.return_value.update(topic="patient_safety", sentiment=sentiment)
    state.failures_left = 3
    with pytest.raises(integration.DestinationError):
        integration.run_workflow(VALID)
    integration.run_workflow(VALID)
    flags = [e for e in events() if e["event"] == "urgent_human_review_required"]
    assert len(flags) == 1 and flags[0]["source_id"] == "FB-001"
    assert caplog.text.count("urgent_human_review_required") == 1
    assert state.records["FB-001"] == dict(json.loads(VALID.read_text()),
                                           **model.return_value, transformation_method="llm")
    model.assert_called_once()


@pytest.mark.parametrize("case", ["normal", "fallback", "invalid"])
def test_no_review_for_other_or_invalid(workflow, monkeypatch, case):
    model, _, _ = workflow
    source = json.loads(VALID.read_text())
    if case == "fallback":
        source["feedback_comment"] = ""
        monkeypatch.setattr(integration, "transform_feedback", llm_transform.transform_feedback)
    if case == "invalid":
        model.return_value.update(topic="patient_safety", sentiment="invalid")
    path = Path("source.json")
    path.write_text(json.dumps(source))
    if case == "invalid":
        with pytest.raises(ValueError):
            integration.run_workflow(path)
    else:
        integration.run_workflow(path)
    assert not any(e["event"] == "urgent_human_review_required" for e in events())


@pytest.mark.parametrize("damage", ["receipt_id", "status", "missing", "code", "record", "partial"])
def test_history_integrity(workflow, damage):
    model, _, _ = workflow
    integration.run_workflow(VALID)
    rows = events()
    if damage == "receipt_id":
        rows[-1]["receipt"]["source_id"] = "another"
    elif damage == "status":
        rows[-1]["receipt"]["status"] = "duplicate"
    elif damage == "missing":
        del rows[-1]["receipt"]
    elif damage == "code":
        rows[-1]["code"] = 200
    elif damage == "record":
        rows[2]["record"]["topic"] = "wrong"
    data = "".join(json.dumps(row) + "\n" for row in rows)
    if damage == "partial":
        data += '{"event":'
    HISTORY.write_text(data)
    with pytest.raises(integration.HistoryError, match="HISTORY_INVALID"):
        integration.run_workflow(VALID)
    model.assert_called_once()
    assert HISTORY.read_text() == data


def test_export_repair_without_redelivery(workflow, monkeypatch):
    model, state, _ = workflow
    with monkeypatch.context() as patch:
        patch.setattr(integration.os, "replace", Mock(side_effect=OSError("private detail")))
        with pytest.raises(integration.ExportError, match="Delivery confirmed"):
            integration.run_workflow(VALID)
    assert events()[-1]["error_code"] == "EVIDENCE_EXPORT_FAILED"
    assert "private detail" not in HISTORY.read_text()
    before = HISTORY.read_bytes()
    monkeypatch.delenv("DESTINATION_API_KEY")
    integration.run_workflow(VALID, recover_examples=True)
    assert HISTORY.read_bytes() == before
    assert json.loads(Path("examples/output_record.json").read_text()) == state.records["FB-001"]
    assert json.loads(Path("examples/llm_response.json").read_text()) == model.return_value
    model.assert_called_once()


def test_no_repair_from_conflict(workflow):
    _, state, _ = workflow
    state.records["FB-001"] = {}
    with pytest.raises(integration.DestinationError, match="409"):
        integration.run_workflow(VALID)
    with pytest.raises(integration.HistoryError):
        integration.run_workflow(VALID, recover_examples=True)
    assert not Path("examples/output_record.json").exists()


@pytest.mark.parametrize("missing", [True, False])
def test_lock_unavailable(workflow, monkeypatch, missing):
    lock = None if missing else Mock(flock=Mock(side_effect=OSError()))
    monkeypatch.setattr(integration, "fcntl", lock)
    with pytest.raises(integration.HistoryError, match="LOCK_UNAVAILABLE"):
        integration.run_workflow(VALID)
    workflow[0].assert_not_called()
    assert not events()


def test_concurrent_processes(workflow):
    """Competing processes share only an isolated journal and local call counters."""
    import os
    import subprocess

    source = dict(json.loads(VALID.read_text()), source_id="DAY4-RACE")
    Path("source.json").write_text(json.dumps(source))
    worker = """
import json, time, httpx
from pathlib import Path
from src import integration
def transform(source):
    with open("calls", "a") as log:
        log.write("model\\n")
    time.sleep(0.2)
    return json.loads(Path("fixture.json").read_text())
def post(self, url, **kwargs):
    with open("calls", "a") as log:
        log.write("post\\n")
    return httpx.Response(201, json={"status":"created","source_id":"DAY4-RACE"})
integration.transform_feedback = transform
httpx.Client.post = post
try:
    print(integration.run_workflow("source.json")["status"])
except integration.DestinationError as error:
    print(error.code)
"""
    Path("fixture.json").write_text(json.dumps(workflow[0].return_value))
    env = {name: os.environ[name] for name in ("DESTINATION_API_KEY", "DESTINATION_API_URL")}
    env["PYTHONPATH"] = str(ROOT)
    children = [subprocess.Popen([sys.executable, "-B", "-c", worker], env=env,
                                 stdout=subprocess.PIPE, text=True) for _ in range(2)]
    try:
        results = [child.communicate(timeout=30)[0].strip() for child in children]
        assert all(child.returncode == 0 for child in children)
    finally:
        for child in children:
            if child.poll() is None:
                child.kill()
                child.wait()
    assert sorted(results) == ["DUPLICATE_SOURCE", "created"]
    assert Path("calls").read_text().splitlines() == ["model", "post"]
    assert sum(e["event"] == "response" for e in events()) == 1


def test_unvalidated_input_redaction(workflow, caplog):
    token = secrets.token_hex(24)
    source = dict(json.loads(VALID.read_text()), source_id=token,
                  feedback_comment="Synthetic Person " + token, department=False)
    Path("private-fixture.json").write_text(json.dumps(source))
    with pytest.raises(InputError) as error:
        integration.run_workflow("private-fixture.json")
    assert token not in caplog.text + str(error.value) + HISTORY.read_text()
    assert events()[-1]["source_id"] is None
    workflow[0].assert_not_called()


def test_provider_error_body_excluded_from_audit(workflow, caplog):
    model, state, key = workflow
    model.side_effect = llm_transform.TransformationError(key)
    with pytest.raises(llm_transform.TransformationError):
        integration.run_workflow(VALID)
    assert key not in HISTORY.read_text() + caplog.text
    assert not state.records
    assert events()[-1]["error_code"] == "LLM_REQUEST_FAILED"


def test_cli_sanitizes_provider_failure(workflow, monkeypatch, capsys):
    model, _, key = workflow
    model.side_effect = llm_transform.TransformationError(key)
    monkeypatch.setattr(sys, "argv", ["integration", str(VALID)])
    with pytest.raises(SystemExit) as stopped:
        integration.main()
    assert stopped.value.code == 1
    captured = capsys.readouterr()
    assert key not in captured.err + captured.out
    assert "LLM_REQUEST_FAILED" in captured.err


def test_interrupted_after_post_does_not_claim_success(workflow, monkeypatch):
    model, state, _ = workflow
    original = httpx.Client.post

    def interrupted(*args, **kwargs):
        assert original(*args, **kwargs).status_code == 201
        raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(httpx.Client, "post", interrupted)
        with pytest.raises(KeyboardInterrupt):
            integration.run_workflow(VALID)
    assert events()[-1]["event"] == "request"
    with pytest.raises(integration.DestinationError, match="409"):
        integration.run_workflow(VALID)
    assert len(state.records) == 1
    model.assert_called_once()
    assert [e["code"] for e in events() if e["event"] == "response"] == [409]
    assert not Path("examples/output_record.json").exists()


def test_unverified_conflict_is_never_success(workflow, monkeypatch):
    model, _, _ = workflow
    monkeypatch.setattr(httpx.Client, "post", lambda *a, **kw: httpx.Response(
        409, json={"status": "duplicate", "source_id": "wrong"}))
    with pytest.raises(integration.DestinationError, match="Invalid"):
        integration.run_workflow(VALID)
    assert events()[-1]["error_code"] == "DESTINATION_RECEIPT_INVALID"
    assert not any(e["event"] == "response" for e in events())
    with pytest.raises(integration.HistoryError):
        integration.run_workflow(VALID, recover_examples=True)
    model.assert_called_once()
