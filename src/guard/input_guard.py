from typing import Tuple

MAX_TOKENS = 1500  # Giới hạn token đầu vào

def check_input_guard(text: str) -> Tuple[bool, int, str]:
    # Kiểm tra input rỗng
    if not text or not text.strip():
        return False, 0, "Input rỗng hoặc chỉ chứa khoảng trắng."

    # Kiểm tra token
    # Lấy nhanh cỡ 1.3 token 1 từ tiếng việt
    token_count = int(len(text.split()) * 1.3)
    if token_count > MAX_TOKENS:
        return False, token_count, f"Vượt quá giới hạn token ({token_count} > {MAX_TOKENS})."

    return True, token_count, "OK"