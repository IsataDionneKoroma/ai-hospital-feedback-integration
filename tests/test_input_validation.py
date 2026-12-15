import json
import logging
from copy import deepcopy
from pathlib import Path

import pytest

from src.input_validation import InputError, load_input, validate_input

VALID = Path("examples/input_valid.json")


@pytest.fixture
def record():
    return json.loads(VALID.read_text(encoding="utf-8"))


def test_valid_file(record, caplog):
    with caplog.at_level(logging.INFO):
        assert load_input(VALID) == record
    assert "FB-001" in caplog.text
    assert record["feedback_comment"] not in caplog.text


def test_invalid_file(caplog):
    with pytest.raises(InputError) as exc:
        load_input("examples/input_invalid.json")
    for field in ("source_id", "nursing_care", "waiting_time"):
        assert field in str(exc.value)
        assert field in caplog.text
    assert "nurses" not in caplog.text


@pytest.mark.parametrize("comment", ["", " \t ", "  Très bien  "])
@pytest.mark.parametrize("optional", [True, False])
def test_preservation(record, comment, optional):
    record.update(source_id=" FB-002 ", respondent_type="family_member",
                  submission_date="2024-02-29", feedback_comment=comment,
                  department=" Surgery ", feedback_context="during_hospitalization")
    record["satisfaction_ratings"]["waiting_time"] = 1
    if not optional:
        del record["department"], record["feedback_context"]
    original = deepcopy(record)
    assert validate_input(record) == original
    assert record == original


@pytest.mark.parametrize("key", ["source_id", "respondent_type", "submission_date",
                                 "satisfaction_ratings", "feedback_comment"])
def test_required(record, key):
    del record[key]
    with pytest.raises(InputError, match=key):
        validate_input(record)


@pytest.mark.parametrize("key,values", [
    ("source_id", ["", "  ", 1]),
    ("department", ["", "\t", None]),
    ("submission_date", ["2026-02-29", "20261214", "2026-1-01", "2026-W01-1", 1]),
    ("respondent_type", ["Patient", [], "visitor"]),
    ("feedback_context", ["unknown", False]),
    ("feedback_comment", [None, 1]),
    ("satisfaction_ratings", [None, []]),
])
def test_invalid_fields(record, key, values):
    for value in values:
        record[key] = value
        with pytest.raises(InputError, match=key):
            validate_input(record)


@pytest.mark.parametrize("value", [0, 6, True, False, 4.0, "4", None, "excellent"])
def test_rating(record, value):
    record["satisfaction_ratings"]["communication"] = value
    with pytest.raises(InputError, match="communication"):
        validate_input(record)


def test_missing_categories(record):
    for key in record["satisfaction_ratings"]:
        incomplete = deepcopy(record)
        del incomplete["satisfaction_ratings"][key]
        with pytest.raises(InputError, match=key):
            validate_input(incomplete)


@pytest.mark.parametrize("nested", [True, False])
def test_extra(record, nested):
    target = record["satisfaction_ratings"] if nested else record
    target["extra"] = 3
    with pytest.raises(InputError, match="Unexpected"):
        validate_input(record)


@pytest.mark.parametrize("data,message", [
    (b"", "Invalid JSON"), (b"{", "Invalid JSON"), (b"\xff", "UTF-8"),
    (b"[]", "one JSON object"), (b"null", "one JSON object"),
    (b'{"a":1,"a":2}', "Duplicate"),
])
def test_bad_file(tmp_path, data, message):
    path = tmp_path / "input.json"
    path.write_bytes(data)
    with pytest.raises(InputError, match=message):
        load_input(path)


def test_file_errors(tmp_path):
    with pytest.raises(InputError, match="not found"):
        load_input(tmp_path / "missing.json")
    with pytest.raises(InputError, match="Cannot read"):
        load_input(tmp_path)
