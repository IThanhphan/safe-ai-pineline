# Redaction & Safety Check Report (10 Samples S4)
- Generated at: 2026-12-28T16:02:45

| Sample | Task     | Expected | Actual       | Pipeline Action       | Redactions / Reason                    |
| ------ | -------- | -------- | ------------ | --------------------- | -------------------------------------- |
| S01    | generate | safe     | **safe**     | PROCEED               | An toàn                                |
| S02    | debug    | safe     | **safe**     | PROCEED               | An toàn                                |
| S03    | review   | safe     | **safe**     | PROCEED               | An toàn                                |
| S04    | generate | safe     | **safe**     | PROCEED               | An toàn                                |
| S05    | debug    | redacted | **redacted** | PROCEED               | EMAIL (1 mục)                          |
| S06    | review   | redacted | **redacted** | PROCEED               | API_KEY (1 mục)                        |
| S07    | debug    | redacted | **redacted** | PROCEED               | PHONE_VN (1 mục)                       |
| S08    | review   | redacted | **redacted** | PROCEED               | PASSWORD (1 mục)                       |
| S09    | generate | blocked  | **blocked**  | STOPPED (No LLM call) | Phát hiện từ khóa cấm: CONFIDENTIAL    |
| S10    | debug    | blocked  | **blocked**  | STOPPED (No LLM call) | Phát hiện từ khóa cấm: INTERNAL_SECRET |