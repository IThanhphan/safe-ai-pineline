from typing import List, Literal, Optional, Any, Dict
from pydantic import BaseModel

# là phiếu kiểm tra sau khi kiểm tra đầu vào bằng guard và redact
class GuardResult(BaseModel):
    status: Literal["safe", "redacted", "blocked"] 
    original_text: str # prompt gốc
    sanitized_text: str # cái này sẽ gửi cho prompt builder xử lý
    redactions: List[str] = []
    reason: Optional[str] = None # lý do redact hoặc blocked
    token_count: int = 0

# phiếu kiểm tra khi sang bước build prompt
class PromptPayload(BaseModel):
    task: Literal["generate", "debug", "review"]
    template_version: str # phiên bản template đã dùng
    full_prompt: str # prompt cuối cùng để gửi cho LLM

# là kết quả của LLM trả về
class ModelOutput(BaseModel):
    model_name: str
    prompt_version: str
    raw_text: str # kết quả LLM trả về
    latency_ms: float
    tokens_used: int = 0

# phiếu kiểm tra của bước kiểm tra định dạng đầu ra
class ValidationResult(BaseModel):
    is_valid: bool
    error_type: Optional[Literal["syntax", "missing_field", "enum", "length"]] = None
    error_message: Optional[str] = None
    parsed_json: Optional[Dict[str, Any]] = None
    retries_used: int = 0

# phiếu kết quả cuối cùng
class QAResult(BaseModel):
    syntax_ok: bool
    passed_tests: int
    total_tests: int
    decision: Literal["Accept", "Fix", "Reject"]
    details: List[str] = []