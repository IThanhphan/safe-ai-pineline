import re
from src.models import GuardResult
from src.guard.input_guard import check_input_guard

# danh sách những từ sẽ dừng ngay pineline khi gặp
BLOCKED_KEYWORDS = [
    "CONFIDENTIAL",
    "INTERNAL_SECRET",
    "TOP SECRET",
    "BẢNG LƯƠNG",
    "SỐ THẺ TÍN DỤNG",
    "PRIVATE KEY",
]

# danh sách những từ redact
REDACT_PATTERNS = [
    ("EMAIL", r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"),
    ("API_KEY", r"\bsk-[a-zA-Z0-9_-]{10,}\b"),
    ("PHONE_VN", r"\b(0[3|5|7|8|9])[0-9]{8}\b"),
    ("PASSWORD", r"(?i)(password|passwd|pwd)\s*[:=]\s*\S+"),
]

def run_safety_check(text: str) -> GuardResult:
    # 1. Input Guard (rỗng / quá token)
    ok, token_count, guard_msg = check_input_guard(text)
    if not ok:
        return GuardResult(
            status="blocked",
            original_text=text,
            sanitized_text="",
            reason=f"Input Guard Failed: {guard_msg}",
            token_count=token_count,
        )

    # 2. Kiểm tra từ khóa cấm -> BLOCKED (dừng pipeline ngay)
    upper_text = text.upper()
    for kw in BLOCKED_KEYWORDS:
        if kw in upper_text:
            return GuardResult(
                status="blocked",
                original_text=text,
                sanitized_text="",
                reason=f"Phát hiện từ khóa cấm: {kw}",
                token_count=token_count,
            )

    # 3. Quét & che thông tin nhạy cảm -> REDACTED
    sanitized = text
    redactions = []
    for label, pattern in REDACT_PATTERNS:
        matches = re.findall(pattern, sanitized) # kiểm tra trong sampels có thông tin nhạy cảm không
        if matches: # có thì redact
            sanitized = re.sub(pattern, f"[REDACTED_{label}]", sanitized)
            redactions.append(f"{label} ({len(matches)} mục)")

    status = "redacted" if redactions else "safe"
    return GuardResult(
        status=status,
        original_text=text,
        sanitized_text=sanitized,
        redactions=redactions,
        reason="Đã che dữ liệu nhạy cảm" if redactions else "An toàn",
        token_count=token_count,
    )