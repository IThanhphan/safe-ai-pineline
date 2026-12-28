# 🛡️ Safe AI Coding Assistant Pipeline

> **NTU Internship 12/2026 — FPT Software AI Sub-Project**  
> **Team (2 Members):**
>
> - **Phat Tran Tien (Dev 1):** Input Guard, Classify & Redact (10 S4 samples), Prompt Builder, Audit/Auto-Reporter, CLI Orchestrator
> - **Thanh Phan Si (Dev 2):** Prompt Library (6 versioned YAML templates), JSON Schema & Pure-Python Validator, Model Runner (2 LLMs + Retry), QA/QC Discount Gate & Tests

---

## 🚀 1. Quick Start & Usage (Clone → Run → Test)

### Prerequisites

- Python **3.10+**
- 2 API Keys miễn phí:
  - `GEMINI_API_KEY` ([Google AI Studio](https://aistudio.google.com/apikey))
  - `GROQ_API_KEY` ([Groq Console](https://console.groq.com/keys))

### Step 1: Clone & Setup Environment

```powershell
git clone <link-repo-github-cua-nhom>
cd <ten-thu-muc-repo>

python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

copy .env.example .env
# Mở file .env và điền GEMINI_API_KEY & GROQ_API_KEY (tuyệt đối không commit .env)
```

### Step 2: Run End-to-End Pipeline (1 Command)

Chạy toàn bộ benchmark (10 samples S4, kiểm chứng 4 lỗi JSON, so sánh Prompt `v1` vs `v2`, chạy đủ `generate / debug / review` & `safe / redacted / blocked` trên 2 models) và tự động xuất báo cáo vào thư mục mới trong `reports/`:

```powershell
python -m src.main --run-all
```

### Step 3: Run Individual Demo Scenarios & Custom Tasks

```powershell
# Chạy nhanh 3 kịch bản Demo bắt buộc (safe / redacted / blocked)
python -m src.main --scenario safe
python -m src.main --scenario redacted
python -m src.main --scenario blocked

# Chạy từng tác vụ coding riêng lẻ với input tự nhập
python -m src.main --task generate --input "Viết hàm calculate_discount(order_value, is_holiday) đúng rule 0/5/10/15%, holiday +5%, cap 18%, round down, âm raise ValueError."
python -m src.main --task debug --input "Hàm tính chiết khấu bị sai ở mốc 10 triệu vào ngày 02/09 (ra 20% thay vì 18%). Hãy debug giúp."
python -m src.main --task review --input "Review đoạn code tính discount: def calc(v): return int(v * 0.05) if v >= 1000000 else 0"

# Chế độ tương tác (nhập trực tiếp trên terminal)
python -m src.main
```

### Step 4: Run Automated Test Suite

```powershell
python -m pytest -v
```

---

## 🏗️ 2. Project Overview & Architecture

Ứng dụng **CLI** xây dựng đường ống kiểm soát (**Pipeline 8 bước**) đứng giữa lập trình viên và LLM để xử lý 3 tác vụ coding (`generate`, `debug`, `review`) một cách **an toàn, đo lường được và kiểm chứng tự động** theo bài toán nghiệp vụ **Discount Test Oracle**.

```text
Developer Request (CLI: --run-all / --scenario / --task & --input / interactive)
   │
   ▼
[Step 1] Input Guard (S1)              ──► Kiểm tra rỗng & giới hạn token (MAX_TOKENS = 1500)
   │
   ▼
[Step 2] Classify & Redact (S3, S4)    ──► Phân loại safe / redacted / blocked trên 10 samples S4
   ├── blocked   ──► ⛔ STOP PIPELINE NGAY (0ms, 0 tokens, Không gọi LLM, Audit Log: Reject)
   └── safe / redacted (che Email, API Key, SĐT VN, Password → [REDACTED_*])
           │
           ▼
[Step 3–4] Prompt Builder & Library (S7, S8) ──► Lắp Role / Context / Task từ 6 templates YAML (v1 / v2)
           │
           ▼
[Step 5] Model Runner (S2)             ──► Chạy 2 models: Gemini (gemini-3.5-flash-lite) vs Groq (openai/gpt-oss-120b)
           │
           ▼
[Step 6] Structured Output (S9)        ──► Pure-Python JSON Validator (4 lỗi) + Retry giới hạn → vẫn lỗi thì Reject
           │
           ▼
[Step 7] QA/QC Gate (S5, S6)           ──► AST Syntax Check + 9 Discount Boundary Tests → Accept / Fix / Reject
           │
           ▼
[Step 8] Audit & Attribution (S3)      ──► Tự động tạo folder mới reports/DDMMYYYY_HHMMSS_<MODE>/ (không ghi đè)
```

### Repository Structure

```text
safe-ai-pipeline/
├─ src/
│  ├─ models.py                   # Pydantic Data Contracts dùng chung toàn pipeline
│  ├─ main.py                     # CLI 1-command entrypoint
│  ├─ guard/input_guard.py        # Step 1: Token & context validation
│  ├─ redact/redactor.py          # Step 2: Classify & Regex PII/Secret redaction
│  ├─ prompt/builder.py           # Step 3: Role/Context/Task prompt builder
│  ├─ runner/model_runner.py      # Step 5: 2-model runner (Gemini + Groq) & bounded retry
│  ├─ validator/json_validator.py # Step 6: Pure-Python JSON Schema validator (4 error types)
│  ├─ qa/discount_qa.py           # Step 7: AST syntax check + 9 Discount Oracle tests
│  └─ audit/reporter.py           # Step 8: Auto-generated Markdown & JSON reports per run
├─ prompts/                       # 6 versioned templates (generate/debug/review v1 & v2)
├─ schemas/                       # response_schema.json (Draft 2020-12)
├─ samples/                       # samples.json (10 mock samples S4: 4 safe, 4 redacted, 2 blocked)
├─ tests/                         # Automated Pytest suite
├─ reports/                       # Auto-generated evidence theo từng lần chạy (KHÔNG viết tay)
├─ .env.example
├─ requirements.txt
└─ README.md
```

---

## 🎯 3. Business Use Case: Discount Test Oracle

Code Python do AI sinh ra (`calculate_discount(order_value, is_holiday=False)`) được kiểm thử tự động trên **9 test cases** phủ toàn bộ mốc biên:

| Mốc kiểm thử                           | Quy tắc nghiệp vụ                     | Kết quả mong đợi                 |
| :------------------------------------- | :------------------------------------ | :------------------------------- |
| `< 1.000.000` (thường & lễ)            | `0%` (không cộng holiday nếu `< 1tr`) | `999.999` → `0đ`                 |
| `1tr` đến `< 5tr`                      | `5%`                                  | `1.000.000` → `50.000đ`          |
| `5tr` đến `< 10tr`                     | `10%`                                 | `5.000.000` → `500.000đ`         |
| `≥ 10tr`                               | `15%`                                 | `10.000.000` → `1.500.000đ`      |
| Holiday (`01/01, 30/04, 01/05, 02/09`) | `+5%` nếu đơn `≥ 1.000.000`           | `1.000.000` (lễ) → `100.000đ`    |
| Trần giảm giá (Cap 18%)                | Tối đa `18%` (không phải `20%`)       | `10.000.000` (lễ) → `1.800.000đ` |
| Round down đến đồng                    | Làm tròn xuống bằng `math.floor()`    | `1.000.015 * 5%` → `50.000đ`     |
| Giá trị âm                             | Báo lỗi dữ liệu không hợp lệ          | `-100` → `raise ValueError`      |

---

## 📊 4. Comparison of Approaches (≥ 2 Approaches)

1. **Prompting Approach (`v1` Before vs `v2` After):**
   - _Approach 1 (`v1` — Before):_ Bỏ trống `role` và `context`, không ép chặt JSON schema & quy tắc Discount → cả 2 models dễ trả sai JSON sau khi hết lượt retry (`0/9`, `Reject`).
   - _Approach 2 (`v2` — After):_ Đầy đủ `Role / Context / Task`, nêu rõ 7 mốc biên Discount, chữ ký hàm và ép raw JSON → cả 2 models đạt **0 retries**, **`9/9` QA tests**, **`Accept` 100%**.
2. **Multi-Model Comparison:**
   - So sánh trực tiếp **`gemini-3.5-flash-lite`** và **`openai/gpt-oss-120b` (Groq)** về `latency_ms`, `tokens`, `retries`, và `Accept / Fix / Reject` (chi tiết trong `model_comparison.md`).
3. **JSON Schema Validation Approach:**
   - Thay vì phụ thuộc thư viện `jsonschema` (chứa DLL Rust `rpds` dễ bị Windows Application Control chặn trên máy doanh nghiệp), nhóm xây dựng **Pure-Python JSON Schema Validator** đọc trực tiếp `schemas/response_schema.json` (Draft 2020-12), bắt chính xác đủ 4 lỗi (`syntax`, `missing_field`, `enum`, `length`) và chạy ổn định trên mọi môi trường.

---

## 📁 5. Auto-Generated Evidence (`reports/`)

Mỗi lần chạy pipeline sẽ tự động tạo **1 thư mục riêng không ghi đè** theo định dạng **`reports/DDMMYYYY_HHMMSS_<MODE>/`** (ví dụ: `reports/28122026_160112_RUN_ALL/`, `reports/28122026_160205_REVIEW/`), chứa các bằng chứng do code tự sinh (không viết tay):

- `redaction_report.md`: Kết quả kiểm tra đủ 10 samples S4 (chứng minh `S09`, `S10` bị `blocked` và dừng pipeline).
- `model_comparison.md`: Bảng so sánh 2 models & Prompt `v1` vs `v2` (Before/After).
- `json_validation_report.md`: Kết quả kiểm chứng đủ 4 lỗi JSON (`syntax`, `missing_field`, `enum`, `length`).
- `qa_audit_report.md`: Báo cáo QA/QC (Syntax/Logic + `Accept/Fix/Reject`) cho 100% runs & bảng AI Attribution tự động lấy theo model thực chạy.
- `audit_log.json`: Nhật ký truy vết đầy đủ định dạng JSON.

---

## 🤝 6. AI Attribution

| Tool / Model                                           | Purpose                                                                         | Human-Written & Reviewed Parts                                                                                                                                                                                                                                       |
| :----------------------------------------------------- | :------------------------------------------------------------------------------ | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `gemini-3.5-flash-lite` & Groq (`openai/gpt-oss-120b`) | Chạy benchmark `generate / debug / review` bài toán Discount trong Model Runner | Nhóm tự cấu hình pipeline, đo hiệu năng, tự động trích xuất tên model vào báo cáo và kiểm định 100% output qua QA Gate                                                                                                                                               |
| AI Coding Assistant (Antigravity / ChatGPT)            | Hỗ trợ phân tích đề bài, gợi ý cấu trúc module và xử lý lỗi môi trường Windows  | Nhóm tự thiết kế cấu trúc repo, viết & tinh chỉnh Guard/Redact (10 samples S4), 6 prompt templates `v1/v2`, Pure-Python JSON Validator, 9 test Discount Oracle, hệ thống folder report theo timestamp, thực hiện Git Fork/PR Peer Review chéo và kiểm thử end-to-end |
