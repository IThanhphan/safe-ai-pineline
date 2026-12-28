# Model Comparison & Prompt Before/After Report
- Generated at: 2026-12-28T15:34:54

| Scenario        | Prompt Version | Model                 | Latency (ms) | Tokens | JSON Valid | Retries | QA Passed | Decision   |
| --------------- | -------------- | --------------------- | ------------ | ------ | ---------- | ------- | --------- | ---------- |
| safe_before_v1  | `generate_v1`  | gemini-3.5-flash-lite | 1724.5       | 503    | FAIL       | 3       | 0/9       | **Reject** |
| safe_before_v1  | `generate_v1`  | openai/gpt-oss-120b   | 1660.9       | 1022   | FAIL       | 3       | 0/9       | **Reject** |
| safe_after_v2   | `generate_v2`  | gemini-3.5-flash-lite | 23127.4      | 1076   | PASS       | 0       | 9/9       | **Accept** |
| safe_after_v2   | `generate_v2`  | openai/gpt-oss-120b   | 1756.8       | 1395   | PASS       | 0       | 9/9       | **Accept** |
| redacted_s05    | `debug_v2`     | gemini-3.5-flash-lite | 1325.4       | 748    | PASS       | 0       | 9/9       | **Accept** |
| redacted_s05    | `debug_v2`     | openai/gpt-oss-120b   | 1861.4       | 1497   | PASS       | 0       | 9/9       | **Accept** |
| blocked_s09     | `N/A`          | NONE (Blocked)        | 0.0          | 0      | FAIL       | 0       | 0/9       | **Reject** |
| safe_review_s03 | `review_v2`    | gemini-3.5-flash-lite | 1478.5       | 624    | PASS       | 0       | 0/9       | **Fix**    |
| safe_review_s03 | `review_v2`    | openai/gpt-oss-120b   | 1365.7       | 892    | PASS       | 0       | 0/9       | **Fix**    |