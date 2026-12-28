# Model Comparison & Prompt Before/After Report
- Generated at: 2026-12-28T16:02:37

| Scenario       | Prompt Version | Model                 | Latency (ms) | Tokens | JSON Valid | Retries | QA Passed | Decision   |
| -------------- | -------------- | --------------------- | ------------ | ------ | ---------- | ------- | --------- | ---------- |
| safe_before_v1 | `generate_v1`  | gemini-3.5-flash-lite | 2215.8       | 490    | FAIL       | 3       | 0/9       | **Reject** |
| safe_before_v1 | `generate_v1`  | openai/gpt-oss-120b   | 1620.6       | 1078   | FAIL       | 3       | 0/9       | **Reject** |
| safe_after_v2  | `generate_v2`  | gemini-3.5-flash-lite | 3720.2       | 1165   | PASS       | 0       | 9/9       | **Accept** |
| safe_after_v2  | `generate_v2`  | openai/gpt-oss-120b   | 1812.2       | 1614   | PASS       | 0       | 9/9       | **Accept** |
| redacted_s05   | `debug_v2`     | gemini-3.5-flash-lite | 1480.2       | 763    | PASS       | 0       | 9/9       | **Accept** |
| redacted_s05   | `debug_v2`     | openai/gpt-oss-120b   | 1279.9       | 1062   | PASS       | 0       | 9/9       | **Accept** |
| review_s03     | `review_v2`    | gemini-3.5-flash-lite | 2141.2       | 559    | PASS       | 0       | 0/9       | **Fix**    |
| review_s03     | `review_v2`    | openai/gpt-oss-120b   | 1520.4       | 1162   | PASS       | 0       | 0/9       | **Fix**    |
| blocked_s09    | `N/A`          | NONE (Blocked)        | 0.0          | 0      | FAIL       | 0       | 0/9       | **Reject** |