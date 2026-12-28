import json
from pathlib import Path
import pytest

from src.redact.redactor import run_safety_check
from src.prompt.builder import build_prompt, list_available_templates


def test_library_has_at_least_3_templates():
    templates = list_available_templates()
    print(f"\n[Prompt Library] Tìm thấy {len(templates)} templates: {templates}")
    assert len(templates) >= 3, f"Cần >= 3 templates, hiện có: {templates}"


def test_compare_before_and_after_builder_from_samples():
    samples = json.loads(Path("samples/samples.json").read_text(encoding="utf-8"))
    templates = list_available_templates()

    # Lấy đại diện 1 mẫu cho mỗi task từ samples (S01: generate, S05: debug/redacted, S03: review)
    picked = [samples[0], samples[4], samples[2]]

    for s in picked:
        guard = run_safety_check(s["text"])
        task = s["task"]

        print("\n" + "=" * 70)
        print(f"Sample {s['id']} | Task: {task} | Guard Status: {guard.status}")
        print(f"GOC:        {s['text']}")
        print(f"SAU REDACT: {guard.sanitized_text}")

        for ver in ["v1", "v2"]:
            if f"{task}_{ver}" in templates:
                p = build_prompt(task, guard.sanitized_text, version=ver)
                print(f"\n--- [{p.template_version}] ({len(p.full_prompt)} ký tự) ---")
                print(p.full_prompt)
                assert "### ROLE" in p.full_prompt
                assert "### CONTEXT" in p.full_prompt
                assert "### TASK" in p.full_prompt
                assert guard.sanitized_text in p.full_prompt


def test_build_prompt_missing_template():
    with pytest.raises(FileNotFoundError):
        build_prompt("generate", "test", version="v99")