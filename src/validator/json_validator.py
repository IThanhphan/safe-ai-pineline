
import json
from pathlib import Path
from typing import Any, Dict

from src.models import ValidationResult


# Xác định đường dẫn schema từ vị trí file hiện tại
BASE_DIR = Path(__file__).resolve().parents[2]
SCHEMA_PATH = BASE_DIR / "schemas" / "response_schema.json"


def load_schema() -> Dict[str, Any]:
    """Đọc JSON Schema."""
    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def clean_markdown(raw_text: str) -> str:
    """Loại bỏ Markdown code fence nếu LLM sử dụng."""
    text = raw_text.strip()

    if text.startswith("```"):
        lines = text.splitlines()

        if lines and lines[0].strip().startswith("```"):
            lines = lines[1:]

        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        text = "\n".join(lines).strip()

    return text


def validate_json(
    raw_text: str,
    retries_used: int = 0
) -> ValidationResult:

    schema = load_schema()

    # Step 1: Clean Markdown
    cleaned_text = clean_markdown(raw_text)

    # Step 2: Syntax validation
    try:
        parsed = json.loads(cleaned_text)

        if not isinstance(parsed, dict):
            raise ValueError("JSON root must be an object")

    except (json.JSONDecodeError, ValueError) as error:
        return ValidationResult(
            is_valid=False,
            error_type="syntax",
            error_message=str(error),
            retries_used=retries_used
        )

    # Step 3: Required fields
    required_fields = schema.get("required", [])

    missing_fields = [
        field for field in required_fields
        if field not in parsed
    ]

    if missing_fields:
        return ValidationResult(
            is_valid=False,
            error_type="missing_field",
            error_message=(
                f"Missing required fields: {missing_fields}"
            ),
            parsed_json=parsed,
            retries_used=retries_used
        )

    # Step 4: Additional properties
    # allowed_fields = schema.get("properties", {}).keys()

    # extra_fields = [
    #     field for field in parsed
    #     if field not in allowed_fields
    # ]

    # if extra_fields:
    #     return ValidationResult(
    #         is_valid=False,
    #         error_type=None,
    #         error_message=(
    #             f"Unexpected fields: {extra_fields}"
    #         ),
    #         parsed_json=parsed,
    #         retries_used=retries_used
    #     )

    # Step 4: Enum validation
    properties = schema.get("properties", {})

    for field in ["task", "confidence"]:
        allowed_values = properties[field].get("enum", [])

        if parsed.get(field) not in allowed_values:
            return ValidationResult(
                is_valid=False,
                error_type="enum",
                error_message=(
                    f"Invalid value for '{field}': "
                    f"{parsed.get(field)}. "
                    f"Allowed values: {allowed_values}"
                ),
                parsed_json=parsed,
                retries_used=retries_used
            )

    # Step 5: Length validation
    for field in ["summary", "code"]:
        rules = properties[field]

        value = parsed.get(field)

        if not isinstance(value, str):
            return ValidationResult(
                is_valid=False,
                error_type="length",
                error_message=(
                    f"Field '{field}' must be a string"
                ),
                parsed_json=parsed,
                retries_used=retries_used
            )

        min_length = rules.get("minLength", 0)
        max_length = rules.get("maxLength", float("inf"))

        if not min_length <= len(value) <= max_length:
            return ValidationResult(
                is_valid=False,
                error_type="length",
                error_message=(
                    f"Field '{field}' length is {len(value)}. "
                    f"Expected: {min_length}-{max_length}"
                ),
                parsed_json=parsed,
                retries_used=retries_used
            )

    # Step 6: Valid
    return ValidationResult(
        is_valid=True,
        parsed_json=parsed,
        retries_used=retries_used
    )
