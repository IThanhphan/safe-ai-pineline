import os
from typing import Tuple
from dotenv import load_dotenv

load_dotenv()

def get_max_tokens() -> int:
    return int(os.getenv("MAX_TOKEN_INPUT", "1500"))

def check_input_guard(text: str) -> Tuple[bool, int, str]:
    # Kiểm tra input rỗng
    if not text or not text.strip():
        return False, 0, "Input rỗng hoặc chỉ chứa khoảng trắng."

    max_token = get_max_tokens()

    # Kiểm tra token
    # Lấy nhanh cỡ 1.3 token 1 từ tiếng việt
    token_count = int(len(text.split()) * 1.3)
    if token_count > max_token:
        return False, token_count, f"Vượt quá giới hạn token ({token_count} > {max_token})."

    return True, token_count, "OK"