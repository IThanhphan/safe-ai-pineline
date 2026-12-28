# Model Comparison & Prompt Before/After Report
- Generated at: 2026-12-28T13:23:55

| Scenario       | Prompt Version | Model                 | Latency (ms) | Tokens | JSON Valid | Retries | QA Passed | Decision   |
| -------------- | -------------- | --------------------- | ------------ | ------ | ---------- | ------- | --------- | ---------- |
| safe_before_v1 | `generate_v1`  | gemini-3.5-flash-lite | 1454.2       | 468    | FAIL       | 3       | 0/9       | **Reject** |
| safe_before_v1 | `generate_v1`  | openai/gpt-oss-120b   | 1702.9       | 1154   | FAIL       | 3       | 0/9       | **Reject** |
| safe_after_v2  | `generate_v2`  | gemini-3.5-flash-lite | 2115.4       | 1099   | PASS       | 0       | 9/9       | **Accept** |
| safe_after_v2  | `generate_v2`  | openai/gpt-oss-120b   | 2325.2       | 2147   | PASS       | 0       | 0/9       | **Reject** |
| redacted_s05   | `debug_v2`     | gemini-3.5-flash-lite | 1445.5       | 737    | PASS       | 0       | 9/9       | **Accept** |
| redacted_s05   | `debug_v2`     | openai/gpt-oss-120b   | 1227.5       | 1006   | PASS       | 0       | 9/9       | **Accept** |
| blocked_s09    | `N/A`          | NONE (Blocked)        | 0.0          | 0      | FAIL       | 0       | 0/9       | **Reject** |