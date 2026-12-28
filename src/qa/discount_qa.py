import ast
import math
from src.models import QAResult

DISCOUNT_TEST_CASES = [
    ("Under 1M (999.999)", 999_999, False, 0),
    ("Under 1M on Holiday (no +5%)", 999_999, True, 0),
    ("Boundary 1M (5%)", 1_000_000, False, 50_000),
    ("Boundary 5M (10%)", 5_000_000, False, 500_000),
    ("Boundary 10M (15%)", 10_000_000, False, 1_500_000),
    ("Holiday 1M (5% + 5% = 10%)", 1_000_000, True, 100_000),
    ("Holiday 10M Cap 18% (not 20%)", 10_000_000, True, 1_800_000),
    ("Round down to VND (1.000.015 * 5%)", 1_000_015, False, 50_000),
]


def evaluate_generated_code(code_str: str) -> QAResult:
    total_tests = len(DISCOUNT_TEST_CASES) + 1  # +1 case giá trị âm
    details = []

    # 1. Kiểm tra cú pháp bằng AST
    try:
        ast.parse(code_str)
    except SyntaxError as e:
        return QAResult(
            syntax_ok=False,
            passed_tests=0,
            total_tests=total_tests,
            decision="Reject",
            details=[f"SyntaxError: {e}"],
        )

    # 2. Thực thi code để lấy hàm calculate_discount
    namespace = {"math": math}
    try:
        exec(code_str, namespace)
    except Exception as e:
        return QAResult(
            syntax_ok=False,
            passed_tests=0,
            total_tests=total_tests,
            decision="Reject",
            details=[f"Runtime load error: {e}"],
        )

    func = namespace.get("calculate_discount")
    if not callable(func):
        return QAResult(
            syntax_ok=True,
            passed_tests=0,
            total_tests=total_tests,
            decision="Fix",
            details=["Thiếu hàm `calculate_discount(order_value, is_holiday=False)`"],
        )

    # 3. Chạy 8 mốc biên
    passed = 0
    for name, order_val, is_hol, expected in DISCOUNT_TEST_CASES:
        try:
            actual = func(order_val, is_hol)
            if actual == expected:
                passed += 1
                details.append(f"PASS: {name} -> {actual}")
            else:
                details.append(f"FAIL: {name} -> expected {expected}, got {actual}")
        except Exception as e:
            details.append(f"ERROR: {name} -> {e}")

    # 4. Chạy mốc giá trị âm (phải raise ValueError)
    try:
        func(-100, False)
        details.append("FAIL: Negative order (-100) -> không raise error")
    except ValueError:
        passed += 1
        details.append("PASS: Negative order (-100) -> raised ValueError")
    except Exception as e:
        details.append(f"FAIL: Negative order (-100) -> sai loại lỗi ({type(e).__name__})")

    decision = "Accept" if passed == total_tests else "Fix"
    return QAResult(
        syntax_ok=True,
        passed_tests=passed,
        total_tests=total_tests,
        decision=decision,
        details=details,
    )