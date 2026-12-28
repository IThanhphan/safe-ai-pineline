🛡️ Safe AI Coding Assistant Pipeline

NTU Internship 12/2026 — FPT Software AI Sub-Project
Team (2 Members):

[Tên Dev 1]: Input Guard, Classify & Redact (10 S4 samples), Prompt Builder, Audit/Auto-Reporter, CLI Orchestrator
[Tên Dev 2]: Prompt Library (6 versioned YAML templates), JSON Schema & Pure-Python Validator, Model Runner (2 LLMs + Retry), QA/QC Discount Gate & Tests

1. Project Overview & Architecture

Ứng dụng CLI xây dựng đường ống (Pipeline 8 bước) đứng giữa lập trình viên và LLM để xử lý 3 tác vụ coding (generate, debug, review) một cách an toàn, đo lường được và kiểm chứng tự động theo bài toán nghiệp vụ chuẩn Discount Test Oracle.

text
Developer Request (CLI: --run-all / --scenario / --task & --input / interactive)
│
▼
[Step 1] Input Guard (S1) ──► Kiểm tra rỗng & giới hạn token (MAX*TOKENS = 1500)
│
▼
[Step 2] Classify & Redact (S3, S4) ──► Phân loại safe / redacted / blocked trên 10 samples S4
├── blocked ──► ⛔ STOP PIPELINE NGAY (Không gọi LLM, ghi Audit Log: Reject)
└── safe / redacted (che Email, API Key, SĐT VN, Password thành [REDACTED*\*])
│
▼
[Step 3–4] Prompt Builder & Library (S7, S8) ──► Lắp Role / Context / Task từ 6 templates YAML (v1 / v2)
│
▼
[Step 5] Model Runner (S2) ──► Chạy song song 2 models: Gemini 2.5 Flash vs Groq (openai/gpt-oss-120b)
│
▼
[Step 6] Structured Output (S9) ──► JSON Schema Validator (bắt đủ 4 lỗi) + Retry tối đa 2 lần → vẫn lỗi thì Reject
│
▼
[Step 7] QA/QC Gate (S5, S6) ──► AST Syntax Check + 9 Discount Boundary Tests → Accept / Fix / Reject
│
▼
[Step 8] Audit & Attribution (S3) ──► Tự động xuất 4 báo cáo Markdown + audit_log.json vào reports/
Repository Structure
text
safe-ai-pipeline/
├─ src/
│ ├─ models.py # Pydantic Data Contracts dùng chung toàn pipeline
│ ├─ main.py # CLI 1-command entrypoint
│ ├─ guard/input_guard.py # Step 1: Token & context validation
│ ├─ redact/redactor.py # Step 2: Classify & Regex PII/Secret redaction
│ ├─ prompt/builder.py # Step 3: Role/Context/Task prompt builder
│ ├─ runner/model_runner.py # Step 5: 2-model runner (Gemini + Groq) & bounded retry
│ ├─ validator/json_validator.py # Step 6: Pure-Python JSON Schema validator (4 error types)
│ ├─ qa/discount_qa.py # Step 7: AST syntax check + 9 Discount Oracle tests
│ └─ audit/reporter.py # Step 8: Auto-generated Markdown & JSON reports
├─ prompts/ # 6 versioned templates (generate/debug/review v1 & v2)
├─ schemas/ # response_schema.json (Draft 2020-12)
├─ samples/ # s4_samples.json (10 mock samples: 4 safe, 4 redacted, 2 blocked)
├─ tests/ # Automated Pytest suite
├─ reports/ # Auto-generated evidence (KHÔNG viết tay)
├─ .env.example
├─ requirements.txt
└─ README.md 2. Setup & Run (Clone → Run Code → Run Tests)
Prerequisites
Python 3.10+
API Keys: GEMINI_API_KEY (Google AI Studio) và GROQ_API_KEY (Groq Console)
Installation
powershell
git clone <link-repo-github-cua-nhom>
cd <ten-thu-muc-repo>
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env

# Mở file .env và điền GEMINI_API_KEY & GROQ_API_KEY (không commit .env lên Git)

Run End-to-End Pipeline (1 Command — Tự sinh toàn bộ reports/)
powershell
python -m src.main --run-all
Run Live Demo Scenarios & Custom Input
powershell

# Chạy từng kịch bản Demo (safe / redacted / blocked)

python -m src.main --scenario safe
python -m src.main --scenario redacted
python -m src.main --scenario blocked

# Hoặc tự nhập yêu cầu bất kỳ

python -m src.main --task debug --input "Sửa lỗi hàm discount, gửi log về dev@fpt.com.vn"
python -m src.main
Run Automated Test Suite
powershell
python -m pytest -v 3. Business Use Case: Discount Test Oracle

Code Python do AI sinh ra (calculate_discount(order_value, is_holiday=False)) được kiểm thử tự động trên 9 test cases phủ toàn bộ mốc biên:

< 1.000.000: 0% (999.999 ngày thường & ngày lễ đều 0đ, không cộng holiday).
1tr – < 5tr: 5% | 5tr – < 10tr: 10% | ≥ 10tr: 15%.
Holiday (01/01, 30/04, 01/05, 02/09): +5% nếu đơn ≥ 1.000.000.
Cap tối đa: 18% (đơn 10tr ngày lễ giảm 1.800.000đ, không phải 20%).
Round down đến đồng: math.floor() (đơn 1.000.015 \* 5% = 50.000,75 → 50.000đ).
Giá trị âm (-100): Bắt buộc raise ValueError. 4. Comparison of Approaches (≥ 2 Approaches)
Prompting Approach (v1 Before vs v2 After):
Approach 1 (v1): Prompt ngắn gọn, bỏ trống role và context, không ràng buộc chặt format JSON & mốc biên Discount → dễ trả kèm markdown hoặc thiếu edge cases.
Approach 2 (v2): Chuẩn hóa đầy đủ Role / Context / Task, quy định rõ 7 mốc biên, chữ ký hàm và ép trả raw JSON khớp response_schema.json → tỷ lệ pass JSON và pass 9/9 QA tests cao và ổn định hơn hẳn.
Multi-Model Comparison:
So sánh trực tiếp Google Gemini (gemini-2.5-flash) và Groq (openai/gpt-oss-120b) về độ trễ (latency_ms), số token, số lần retry JSON và quyết định Accept / Fix / Reject (chi tiết trong reports/model_comparison.md).
JSON Schema Validation Approach:
Thay vì phụ thuộc thư viện jsonschema (dùng DLL Rust rpds dễ bị Windows Application Control chặn trên máy doanh nghiệp), nhóm xây dựng Pure-Python Schema Validator đọc trực tiếp schemas/response_schema.json (Draft 2020-12), bắt chính xác đủ 4 lỗi (syntax, missing_field, enum, length) và chạy ổn định 100% trên mọi môi trường Windows/Linux. 5. Auto-Generated Evidence (reports/)

Toàn bộ bằng chứng trong reports/ được sinh tự động bởi lệnh python -m src.main --run-all (không viết tay):

reports/redaction_report.md: Kết quả kiểm tra đủ 10 samples S4 (chứng minh S09, S10 bị blocked và dừng pipeline).
reports/model_comparison.md: Bảng so sánh 2 models & Prompt v1 vs v2 (Before/After).
reports/json_validation_report.md: Kết quả kiểm chứng đủ 4 loại lỗi JSON (syntax, missing_field, enum, length).
reports/qa_audit_report.md: Báo cáo QA/QC (Syntax/Logic + Accept/Fix/Reject) cho 100% runs & bảng Attribution.
reports/audit_log.json: Nhật ký truy vết đầy đủ dạng JSON.
