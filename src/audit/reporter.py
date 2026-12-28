import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

BASE_DIR = Path(__file__).resolve().parents[2]
REPORTS_DIR = BASE_DIR / "reports"


def create_run_report_dir(mode: str) -> Path:
    """Tạo thư mục báo cáo riêng cho mỗi lần chạy: DDMMYYYY_HHMMSS_<MODE>."""
    timestamp = datetime.now().strftime("%d%m%Y_%H%M%S")
    safe_mode = mode.strip().upper().replace(" ", "_").replace("-", "_")
    run_dir = REPORTS_DIR / f"{timestamp}_{safe_mode}"
    run_dir.mkdir(parents=True, exist_ok=True)
    return run_dir


def _resolve_dir(output_dir: Optional[Path]) -> Path:
    target = output_dir or REPORTS_DIR
    target.mkdir(parents=True, exist_ok=True)
    return target


def _format_table(headers: List[str], rows: List[List[Any]]) -> List[str]:
    str_rows = [[str(c) for c in row] for row in rows]
    widths = [
        max(len(headers[i]), *(len(r[i]) for r in str_rows)) if str_rows else len(headers[i])
        for i in range(len(headers))
    ]
    fmt = lambda row: "| " + " | ".join(row[i].ljust(widths[i]) for i in range(len(headers))) + " |"
    sep = "| " + " | ".join("-" * widths[i] for i in range(len(headers))) + " |"
    return [fmt(headers), sep, *(fmt(r) for r in str_rows)]


def save_audit_log(records: List[Dict[str, Any]], output_dir: Optional[Path] = None):
    target = _resolve_dir(output_dir)
    (target / "audit_log.json").write_text(
        json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def generate_redaction_report(results: List[Dict[str, Any]], output_dir: Optional[Path] = None):
    target = _resolve_dir(output_dir)
    headers = ["Sample", "Task", "Expected", "Actual", "Pipeline Action", "Redactions / Reason"]
    rows = []
    for r in results:
        action = "STOPPED (No LLM call)" if r["actual"] == "blocked" else "PROCEED"
        detail = ", ".join(r["redactions"]) if r["redactions"] else r["reason"]
        rows.append([r["id"], r["task"], r["expected"], f"**{r['actual']}**", action, detail])

    lines = [
        "# Redaction & Safety Check Report (10 Samples S4)",
        f"- Generated at: {datetime.now().isoformat(timespec='seconds')}",
        "",
        *_format_table(headers, rows),
    ]
    (target / "redaction_report.md").write_text("\n".join(lines), encoding="utf-8")


def generate_model_comparison_report(runs: List[Dict[str, Any]], output_dir: Optional[Path] = None):
    target = _resolve_dir(output_dir)
    headers = ["Scenario", "Prompt Version", "Model", "Latency (ms)", "Tokens", "JSON Valid", "Retries", "QA Passed", "Decision"]
    rows = [
        [
            r["scenario"],
            f"`{r['prompt_version']}`",
            r["model"],
            r["latency_ms"],
            r["tokens"],
            "PASS" if r["json_valid"] else "FAIL",
            r["retries"],
            f"{r['qa_passed']}/{r['qa_total']}",
            f"**{r['decision']}**",
        ]
        for r in runs
    ]
    lines = [
        "# Model Comparison & Prompt Before/After Report",
        f"- Generated at: {datetime.now().isoformat(timespec='seconds')}",
        "",
        *_format_table(headers, rows),
    ]
    (target / "model_comparison.md").write_text("\n".join(lines), encoding="utf-8")


def generate_json_validation_report(cases: List[Dict[str, Any]], output_dir: Optional[Path] = None):
    target = _resolve_dir(output_dir)
    headers = ["Test Case", "Expected Error", "Detected Error", "Passed", "Details"]
    rows = [
        [
            c["name"],
            f"`{c['expected']}`",
            f"`{c['detected']}`",
            "PASS" if c["passed"] else "FAIL",
            c["message"],
        ]
        for c in cases
    ]
    lines = [
        "# JSON Schema Validation Report (4 Mandatory Error Types)",
        f"- Generated at: {datetime.now().isoformat(timespec='seconds')}",
        "",
        *_format_table(headers, rows),
    ]
    (target / "json_validation_report.md").write_text("\n".join(lines), encoding="utf-8")


def generate_qa_audit_report(runs: List[Dict[str, Any]], output_dir: Optional[Path] = None):
    target = _resolve_dir(output_dir)
    qa_headers = ["Run ID", "Scenario", "Model", "Prompt", "Syntax", "Logic Tests", "Decision"]
    qa_rows = [
        [
            f"RUN-{idx:02d}",
            r["scenario"],
            r["model"],
            f"`{r['prompt_version']}`",
            "PASS" if r.get("syntax_ok") else "FAIL / N/A",
            f"{r['qa_passed']}/{r['qa_total']}",
            f"**{r['decision']}**",
        ]
        for idx, r in enumerate(runs, 1)
    ]

    # Tự động lấy danh sách các model đã chạy thực tế (không hardcode)
    models = sorted({
        r["model"]
        for r in runs
        if r.get("model") and r["model"] != "NONE (Blocked)"
    })
    model_names = ", ".join(models) if models else "No model executed"

    attr_headers = ["Tool / Model", "Purpose", "Human Written / Reviewed Parts"]
    attr_rows = [
        [
            model_names,
            "Generate/Debug/Review Discount logic via Pipeline",
            "Team designed guard/redact rules, versioned prompts, pure-Python JSON schema validator, Discount Test Oracle, CLI & peer-reviewed all PRs",
        ]
    ]

    lines = [
        "# QA/QC Gate & AI Attribution Report",
        f"- Generated at: {datetime.now().isoformat(timespec='seconds')}",
        "",
        "## 1. QA/QC Run Results (100% Runs Tracked)",
        *_format_table(qa_headers, qa_rows),
        "",
        "## 2. AI Attribution",
        *_format_table(attr_headers, attr_rows),
    ]
    (target / "qa_audit_report.md").write_text("\n".join(lines), encoding="utf-8")