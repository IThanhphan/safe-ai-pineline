# Model Comparison & Prompt Before/After Report
- Generated at: 2026-12-28T16:10:22

| Scenario        | Prompt Version | Model                 | Latency (ms) | Tokens | JSON Valid | Retries | QA Passed | Decision   |
| --------------- | -------------- | --------------------- | ------------ | ------ | ---------- | ------- | --------- | ---------- |
| safe_before_v1  | `generate_v1`  | gemini-3.5-flash-lite | 3185.8       | 495    | FAIL       | 3       | 0/9       | **Reject** |
| safe_before_v1  | `generate_v1`  | openai/gpt-oss-120b   | 1567.5       | 1020   | FAIL       | 3       | 0/9       | **Reject** |
| safe_after_v2   | `generate_v2`  | gemini-3.5-flash-lite | 3046.7       | 1222   | PASS       | 0       | 9/9       | **Accept** |
| safe_after_v2   | `generate_v2`  | openai/gpt-oss-120b   | 1729.2       | 1743   | PASS       | 0       | 9/9       | **Accept** |
| redacted_s05    | `debug_v2`     | gemini-3.5-flash-lite | 2517.7       | 747    | PASS       | 0       | 9/9       | **Accept** |
| redacted_s05    | `debug_v2`     | openai/gpt-oss-120b   | 1241.2       | 1108   | PASS       | 0       | 9/9       | **Accept** |
| review_s03      | `review_v2`    | gemini-3.5-flash-lite | 2440.2       | 524    | PASS       | 0       | 0/9       | **Fix**    |
| review_s03      | `review_v2`    | openai/gpt-oss-120b   | 1386.8       | 1009   | PASS       | 0       | 0/9       | **Fix**    |
| blocked_s09     | `N/A`          | NONE (Blocked)        | 0.0          | 0      | FAIL       | 0       | 0/9       | **Reject** |
| safe_review_s03 | `review_v2`    | gemini-3.5-flash-lite | 1056.4       | 577    | PASS       | 0       | 0/9       | **Fix**    |
| safe_review_s03 | `review_v2`    | openai/gpt-oss-120b   | 1330.9       | 1002   | PASS       | 0       | 0/9       | **Fix**    |