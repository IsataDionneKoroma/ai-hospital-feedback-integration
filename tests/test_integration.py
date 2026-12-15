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
