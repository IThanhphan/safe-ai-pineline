# Model Comparison & Prompt Before/After Report
- Generated at: 2026-12-28T16:03:21

| Scenario       | Prompt Version | Model                 | Latency (ms) | Tokens | JSON Valid | Retries | QA Passed | Decision   |
| -------------- | -------------- | --------------------- | ------------ | ------ | ---------- | ------- | --------- | ---------- |
| safe_before_v1 | `generate_v1`  | gemini-3.5-flash-lite | 1716.3       | 481    | FAIL       | 3       | 0/9       | **Reject** |
| safe_before_v1 | `generate_v1`  | openai/gpt-oss-120b   | 1417.3       | 1015   | FAIL       | 3       | 0/9       | **Reject** |
| safe_after_v2  | `generate_v2`  | gemini-3.5-flash-lite | 2185.2       | 1115   | PASS       | 0       | 9/9       | **Accept** |
| safe_after_v2  | `generate_v2`  | openai/gpt-oss-120b   | 1665.3       | 1398   | PASS       | 0       | 9/9       | **Accept** |
| redacted_s05   | `debug_v2`     | gemini-3.5-flash-lite | 1482.1       | 744    | PASS       | 0       | 9/9       | **Accept** |
| redacted_s05   | `debug_v2`     | openai/gpt-oss-120b   | 7818.2       | 1221   | PASS       | 0       | 9/9       | **Accept** |
| review_s03     | `review_v2`    | gemini-3.5-flash-lite | 1385.1       | 475    | PASS       | 0       | 0/9       | **Fix**    |
| review_s03     | `review_v2`    | openai/gpt-oss-120b   | 7433.6       | 998    | PASS       | 0       | 0/9       | **Fix**    |
| blocked_s09    | `N/A`          | NONE (Blocked)        | 0.0          | 0      | FAIL       | 0       | 0/9       | **Reject** |