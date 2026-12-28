import os
import time
from typing import Tuple
from dotenv import load_dotenv
from google import genai
from groq import Groq

from src.models import ModelOutput, ValidationResult
from src.validator.json_validator import validate_json

load_dotenv()

google_model_name = os.getenv("GOOGLE_MODEL_NAME")
groq_model_name = os.getenv("GROQ_MODEL_NAME")

def call_gemini(prompt: str, prompt_version: str, model_id: str = google_model_name) -> ModelOutput:
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Thiếu GOOGLE_API_KEY trong file .env")
    client = genai.Client(api_key=api_key)
    t0 = time.perf_counter()
    resp = client.models.generate_content(model=model_id, contents=prompt)
    latency_ms = round((time.perf_counter() - t0) * 1000, 1)
    tokens = getattr(getattr(resp, "usage_metadata", None), "total_token_count", 0) or 0
    return ModelOutput(
        model_name=model_id,
        prompt_version=prompt_version,
        raw_text=resp.text or "",
        latency_ms=latency_ms,
        tokens_used=tokens,
    )

def call_groq(prompt: str, prompt_version: str, model_id: str = groq_model_name) -> ModelOutput:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("Thiếu GROQ_API_KEY trong file .env")
    client = Groq(api_key=api_key)
    t0 = time.perf_counter()
    resp = client.chat.completions.create(
        model=model_id,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
    )
    latency_ms = round((time.perf_counter() - t0) * 1000, 1)
    tokens = getattr(getattr(resp, "usage", None), "total_tokens", 0) or 0
    text = resp.choices[0].message.content or ""
    return ModelOutput(
        model_name=model_id,
        prompt_version=prompt_version,
        raw_text=text,
        latency_ms=latency_ms,
        tokens_used=tokens,
    )

MODEL_RUNNERS = {
    "gemini": call_gemini,
    "groq": call_groq,
}

def run_model_with_retry(
    provider: str, prompt: str, prompt_version: str, max_retries: int = 3
) -> Tuple[ModelOutput, ValidationResult]:
    # Gọi LLM + kiểm tra JSON Schema. Sai JSON thì retry tối đa max_retries lần
    runner_fn = MODEL_RUNNERS[provider]
    current_prompt = prompt
    last_out = None
    last_val = None

    for attempt in range(max_retries + 1):
        out = runner_fn(current_prompt, prompt_version)
        val = validate_json(out.raw_text, retries_used=attempt)
        last_out, last_val = out, val
        if val.is_valid:
            return out, val
        current_prompt = (
            f"{prompt}\n\n"
            f"IMPORTANT: Your previous response failed JSON validation "
            f"({val.error_type}: {val.error_message}). "
            f"Return ONLY valid raw JSON strictly matching the schema."
        )

    return last_out, last_val