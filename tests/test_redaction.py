import json
from pathlib import Path
from src.redact.redactor import run_safety_check

def test_all_10_s4_samples():
    samples = json.loads(Path("samples/samples.json").read_text(encoding="utf-8"))
    assert len(samples) == 10

    print("\n" + "=" * 80)
    print("KẾT QUẢ KIỂM TRA 10 SAMPLES S4 (ORIGINAL vs AFTER REDACT)")
    print("=" * 80)

    for s in samples:
        res = run_safety_check(s["text"])

        print(f"\n[{s['id']}] Task: {s['task']} | Expected: {s['expected']} -> Actual: {res.status.upper()}")
        print(f"  • Original : {res.original_text}")
        if res.status == "blocked":
            print(f"  • After    : <STOPPED PIPELINE - KHÔNG GỬI LÊN LLM>")
            print(f"  • Reason   : {res.reason}")
        else:
            print(f"  • After    : {res.sanitized_text}")
            if res.redactions:
                print(f"  • Redacted : {', '.join(res.redactions)}")

        assert res.status == s["expected"], (
            f"Sample {s['id']} failed: expected {s['expected']}, got {res.status}"
        )
        if s["expected"] == "blocked":
            assert res.sanitized_text == ""
        elif s["expected"] == "redacted":
            assert "[REDACTED_" in res.sanitized_text

    print("\n" + "=" * 80)