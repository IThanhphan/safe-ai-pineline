from typing import List, Literal, Optional, Any, Dict
from pydantic import BaseModel

class GuardResult(BaseModel):
    status: Literal["safe", "redacted", "blocked"]
    original_text: str
    sanitized_text: str
    redactions: List[str] = []
    reason: Optional[str] = None
    token_count: int = 0

class PromptPayload(BaseModel):
    task: Literal["generate", "debug", "review"]
    template_version: str
    full_prompt: str

class ModelOutput(BaseModel):
    model_name: str
    prompt_version: str
    raw_text: str
    latency_ms: float
    tokens_used: int = 0

class ValidationResult(BaseModel):
    is_valid: bool
    error_type: Optional[Literal["syntax", "missing_field", "enum", "length"]] = None
    error_message: Optional[str] = None
    parsed_json: Optional[Dict[str, Any]] = None
    retries_used: int = 0

class QAResult(BaseModel):
    syntax_ok: bool
    passed_tests: int
    total_tests: int
    decision: Literal["Accept", "Fix", "Reject"]
    details: List[str] = []