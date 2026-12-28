import argparse
import json
from datetime import datetime
from pathlib import Path
from rich.console import Console
from rich.table import Table

from src.redact.redactor import run_safety_check
from src.prompt.builder import build_prompt
from src.runner.model_runner import run_model_with_retry
from src.validator.json_validator import validate_json
from src.qa.discount_qa import evaluate_generated_code
from src.audit.reporter import (
    create_run_report_dir,
    save_audit_log,
    generate_redaction_report,
    generate_model_comparison_report,
    generate_json_validation_report,
    generate_qa_audit_report,
)

BASE_DIR = Path(__file__).resolve().parents[1]
SAMPLES_PATH = BASE_DIR / "samples" / "samples.json"
console = Console()


def run_single_pipeline(
    scenario_name: str,
    task: str,
    user_input: str,
    version: str = "v2",
    providers=("gemini", "groq"),
):
    console.rule(f"[bold cyan]Scenario: {scenario_name} | Task: {task} | Prompt: {version}")
    guard = run_safety_check(user_input)

    if guard.status == "blocked":
        console.print(f"[bold red]⛔ BLOCKED:[/bold red] {guard.reason} -> Pipeline STOPPED (No LLM call).")
        return [{
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "scenario": scenario_name,
            "guard_status": "blocked",
            "prompt_version": "N/A",
            "model": "NONE (Blocked)",
            "latency_ms": 0.0,
            "tokens": 0,
            "json_valid": False,
            "retries": 0,
            "syntax_ok": False,
            "qa_passed": 0,
            "qa_total": 9,
            "decision": "Reject",
            "reason": guard.reason,
        }]

    if guard.status == "redacted":
        console.print(f"[bold yellow]⚠️ REDACTED:[/bold yellow] {guard.redactions}")
        console.print(f"   Sanitized: {guard.sanitized_text}")
    else:
        console.print(f"[bold green]✅ SAFE[/bold green] (tokens ~ {guard.token_count})")

    prompt_payload = build_prompt(task, guard.sanitized_text, version=version)
    records = []

    for provider in providers:
        out, val = run_model_with_retry(provider, prompt_payload.full_prompt, prompt_payload.template_version)
        if not val.is_valid:
            qa_passed, qa_total, syntax_ok, decision = 0, 9, False, "Reject"
            console.print(
                f"  [red]✗ {out.model_name}[/red] -> Invalid JSON ({val.error_type}) "
                f"after {val.retries_used} retries -> [bold red]Reject[/bold red]"
            )
        else:
            qa = evaluate_generated_code(val.parsed_json["code"])
            qa_passed, qa_total, syntax_ok, decision = qa.passed_tests, qa.total_tests, qa.syntax_ok, qa.decision
            color = "green" if decision == "Accept" else ("yellow" if decision == "Fix" else "red")
            console.print(
                f"  [{color}]● {out.model_name}[/{color}] ({out.latency_ms}ms) -> JSON OK (retries={val.retries_used}) "
                f"-> QA {qa_passed}/{qa_total} -> [bold {color}]{decision}[/bold {color}]"
            )

        records.append({
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "scenario": scenario_name,
            "guard_status": guard.status,
            "prompt_version": prompt_payload.template_version,
            "model": out.model_name,
            "latency_ms": out.latency_ms,
            "tokens": out.tokens_used,
            "json_valid": val.is_valid,
            "retries": val.retries_used,
            "syntax_ok": syntax_ok,
            "qa_passed": qa_passed,
            "qa_total": qa_total,
            "decision": decision,
        })
    return records


def run_all_benchmarks():
    run_dir = create_run_report_dir("RUN_ALL")
    samples = json.loads(SAMPLES_PATH.read_text(encoding="utf-8"))

    # 1. Redaction Report (10 samples S4)
    redaction_results = []
    for s in samples:
        g = run_safety_check(s["text"])
        redaction_results.append({
            "id": s["id"], "task": s["task"], "expected": s["expected"],
            "actual": g.status, "redactions": g.redactions, "reason": g.reason or "",
        })
    generate_redaction_report(redaction_results, output_dir=run_dir)

    # 2. JSON Validation Report (4 lỗi)
    json_probes = [
        ("Syntax Error", "{broken_json", "syntax"),
        ("Missing Field", json.dumps({"task": "generate", "summary": "Thiếu code và confidence"}), "missing_field"),
        ("Invalid Enum", json.dumps({"task": "invalid", "summary": "Đủ độ dài tối thiểu rồi", "code": "def calculate_discount(v): return 0", "confidence": "high"}), "enum"),
        ("Length Violation", json.dumps({"task": "generate", "summary": "Ngắn", "code": "def calculate_discount(v): return 0", "confidence": "high"}), "length"),
    ]
    json_cases = []
    for name, raw, exp in json_probes:
        v = validate_json(raw)
        json_cases.append({
            "name": name, "expected": exp, "detected": v.error_type,
            "passed": (not v.is_valid and v.error_type == exp), "message": v.error_message,
        })
    generate_json_validation_report(json_cases, output_dir=run_dir)

    # 3. End-to-End (đủ generate v1/v2, debug redacted, review, blocked)
    all_runs = []
    all_runs += run_single_pipeline("safe_before_v1", "generate", samples[0]["text"], version="v1")
    all_runs += run_single_pipeline("safe_after_v2", "generate", samples[0]["text"], version="v2")
    all_runs += run_single_pipeline("redacted_s05", "debug", samples[4]["text"], version="v2")
    all_runs += run_single_pipeline("review_s03", "review", samples[2]["text"], version="v2")
    all_runs += run_single_pipeline("blocked_s09", "generate", samples[8]["text"], version="v2")
    all_runs += run_single_pipeline("safe_review_s03", "review", samples[2]["text"], version="v2")

    generate_model_comparison_report(all_runs, output_dir=run_dir)
    generate_qa_audit_report(all_runs, output_dir=run_dir)
    save_audit_log(all_runs, output_dir=run_dir)

    table = Table(title=f"Pipeline Benchmark Summary ({run_dir.name})")
    for col in ["Scenario", "Prompt", "Model", "JSON", "QA", "Decision"]:
        table.add_column(col)
    for r in all_runs:
        table.add_row(
            r["scenario"], r["prompt_version"], r["model"],
            "OK" if r["json_valid"] else "FAIL",
            f"{r['qa_passed']}/{r['qa_total']}", r["decision"],
        )
    console.print(table)
    console.print(f"[bold green]✔ Đã xuất đủ báo cáo vào: {run_dir}[/bold green]")


def _save_single_run_reports(records, mode: str):
    run_dir = create_run_report_dir(mode)
    generate_model_comparison_report(records, output_dir=run_dir)
    generate_qa_audit_report(records, output_dir=run_dir)
    save_audit_log(records, output_dir=run_dir)
    console.print(f"[bold green]✔ Đã lưu báo cáo lần chạy này tại: {run_dir}[/bold green]")


def main():
    parser = argparse.ArgumentParser(description="Safe AI Coding Assistant Pipeline CLI")
    parser.add_argument("--run-all", action="store_true", help="Chạy đủ 10 samples + tự sinh toàn bộ reports/")
    parser.add_argument("--scenario", choices=["safe", "redacted", "blocked"], help="Chạy nhanh 1 trong 3 kịch bản mẫu")
    parser.add_argument("--task", choices=["generate", "debug", "review"], help="Loại tác vụ khi tự nhập input")
    parser.add_argument("--input", type=str, help="Nội dung yêu cầu coding người dùng tự nhập")
    args = parser.parse_args()

    if args.run_all:
        run_all_benchmarks()
    elif args.scenario:
        samples = json.loads(SAMPLES_PATH.read_text(encoding="utf-8"))
        pick = {"safe": samples[0], "redacted": samples[4], "blocked": samples[8]}[args.scenario]
        records = run_single_pipeline(f"demo_{args.scenario}", pick["task"], pick["text"], version="v2")
        _save_single_run_reports(records, mode=f"DEMO_{args.scenario}")
    elif args.task and args.input:
        records = run_single_pipeline(f"custom_{args.task}", args.task, args.input, version="v2")
        _save_single_run_reports(records, mode=args.task)
    else:
        task = input("Chọn task (generate / debug / review): ").strip() or "generate"
        user_text = input("Nhập yêu cầu coding của bạn: ").strip()
        records = run_single_pipeline(f"interactive_{task}", task, user_text, version="v2")
        _save_single_run_reports(records, mode=task)


if __name__ == "__main__":
    main()