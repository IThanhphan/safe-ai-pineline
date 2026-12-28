import json
from src.models import ModelOutput
from src.runner import model_runner


def test_retry_stops_at_max_retries_when_always_invalid(monkeypatch):
    calls = {"count": 0}

    def fake_bad_model(prompt: str, prompt_version: str) -> ModelOutput:
        calls["count"] += 1
        return ModelOutput(
            model_name="fake-model",
            prompt_version=prompt_version,
            raw_text="{broken json",
            latency_ms=10.0,
            tokens_used=5,
        )

    monkeypatch.setitem(model_runner.MODEL_RUNNERS, "fake", fake_bad_model)
    out, val = model_runner.run_model_with_retry("fake", "test prompt", "generate_v2", max_retries=2)

    assert calls["count"] == 3  # 1 lần đầu + 2 lần retry
    assert val.is_valid is False
    assert val.error_type == "syntax"
    assert val.retries_used == 2


def test_retry_succeeds_on_second_attempt(monkeypatch):
    valid_json = json.dumps({
        "task": "generate",
        "summary": "Hàm tính chiết khấu đầy đủ mốc biên và ngày lễ.",
        "code": "def calculate_discount(order_value, is_holiday=False):\n    return 0",
        "confidence": "high",
    })
    responses = ["{broken json", valid_json]

    def fake_flaky_model(prompt: str, prompt_version: str) -> ModelOutput:
        return ModelOutput(
            model_name="fake-model",
            prompt_version=prompt_version,
            raw_text=responses.pop(0),
            latency_ms=12.0,
            tokens_used=20,
        )

    monkeypatch.setitem(model_runner.MODEL_RUNNERS, "fake", fake_flaky_model)
    out, val = model_runner.run_model_with_retry("fake", "test prompt", "generate_v2", max_retries=2)

    assert val.is_valid is True
    assert val.retries_used == 1