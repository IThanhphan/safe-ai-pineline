# Model Comparison & Prompt Before/After Report
- Generated at: 2026-12-28T16:05:06

| Scenario        | Prompt Version | Model                 | Latency (ms) | Tokens | JSON Valid | Retries | QA Passed | Decision   |
| --------------- | -------------- | --------------------- | ------------ | ------ | ---------- | ------- | --------- | ---------- |
| custom_generate | `generate_v2`  | gemini-3.5-flash-lite | 2623.3       | 1248   | PASS       | 0       | 9/9       | **Accept** |
| custom_generate | `generate_v2`  | openai/gpt-oss-120b   | 2233.4       | 1944   | PASS       | 0       | 9/9       | **Accept** |