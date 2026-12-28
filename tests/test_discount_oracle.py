from src.qa.discount_qa import evaluate_generated_code

GOOD_CODE = """
import math

def calculate_discount(order_value: float, is_holiday: bool = False) -> int:
    if order_value < 0:
        raise ValueError("Order value cannot be negative")
    if order_value < 1_000_000:
        rate = 0.0
    elif order_value < 5_000_000:
        rate = 0.05
    elif order_value < 10_000_000:
        rate = 0.10
    else:
        rate = 0.15
    if is_holiday and order_value >= 1_000_000:
        rate = min(rate + 0.05, 0.18)
    return math.floor(order_value * rate)
"""

BUGGY_CODE = """
def calculate_discount(order_value, is_holiday=False):
    return int(order_value * 0.20)
"""


def test_qa_accept_good_code():
    res = evaluate_generated_code(GOOD_CODE)
    assert res.syntax_ok is True
    assert res.passed_tests == res.total_tests
    assert res.decision == "Accept"


def test_qa_fix_buggy_code():
    res = evaluate_generated_code(BUGGY_CODE)
    assert res.syntax_ok is True
    assert res.decision == "Fix"


def test_qa_reject_syntax_error():
    res = evaluate_generated_code("def calculate_discount(x: return 0")
    assert res.syntax_ok is False
    assert res.decision == "Reject"