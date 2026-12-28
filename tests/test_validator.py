
import json
import pytest

from src.validator.json_validator import validate_json


# JSON hợp lệ dùng chung cho các test
VALID_RESPONSE = {
    "task": "generate",
    "summary": "Create a function to calculate average values.",
    "code": "def average(numbers):\n    return sum(numbers) / len(numbers)",
    "confidence": "high"
}


def test_valid_json():
    raw_text = json.dumps(VALID_RESPONSE)

    result = validate_json(raw_text)

    assert result.is_valid is True
    assert result.error_type is None
    assert result.parsed_json == VALID_RESPONSE


def test_syntax_error():
    raw_text = '{"task": "generate", "summary": "Invalid JSON"'

    result = validate_json(raw_text)

    assert result.is_valid is False
    assert result.error_type == "syntax"


def test_missing_field_error():
    invalid_data = VALID_RESPONSE.copy()
    del invalid_data["code"]

    raw_text = json.dumps(invalid_data)

    result = validate_json(raw_text)

    assert result.is_valid is False
    assert result.error_type == "missing_field"


def test_enum_error():
    invalid_data = VALID_RESPONSE.copy()
    invalid_data["task"] = "hack_system"

    raw_text = json.dumps(invalid_data)

    result = validate_json(raw_text)

    assert result.is_valid is False
    assert result.error_type == "enum"


def test_length_error():
    invalid_data = VALID_RESPONSE.copy()
    invalid_data["summary"] = "Ngắn"

    raw_text = json.dumps(invalid_data, ensure_ascii=False)

    result = validate_json(raw_text)

    assert result.is_valid is False
    assert result.error_type == "length"
