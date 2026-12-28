# QA/QC Gate & AI Attribution Report
- Generated at: 2026-12-28T16:10:22

## 1. QA/QC Run Results (100% Runs Tracked)
| Run ID | Scenario        | Model                 | Prompt        | Syntax     | Logic Tests | Decision   |
| ------ | --------------- | --------------------- | ------------- | ---------- | ----------- | ---------- |
| RUN-01 | safe_before_v1  | gemini-3.5-flash-lite | `generate_v1` | FAIL / N/A | 0/9         | **Reject** |
| RUN-02 | safe_before_v1  | openai/gpt-oss-120b   | `generate_v1` | FAIL / N/A | 0/9         | **Reject** |
| RUN-03 | safe_after_v2   | gemini-3.5-flash-lite | `generate_v2` | PASS       | 9/9         | **Accept** |
| RUN-04 | safe_after_v2   | openai/gpt-oss-120b   | `generate_v2` | PASS       | 9/9         | **Accept** |
| RUN-05 | redacted_s05    | gemini-3.5-flash-lite | `debug_v2`    | PASS       | 9/9         | **Accept** |
| RUN-06 | redacted_s05    | openai/gpt-oss-120b   | `debug_v2`    | PASS       | 9/9         | **Accept** |
| RUN-07 | review_s03      | gemini-3.5-flash-lite | `review_v2`   | PASS       | 0/9         | **Fix**    |
| RUN-08 | review_s03      | openai/gpt-oss-120b   | `review_v2`   | PASS       | 0/9         | **Fix**    |
| RUN-09 | blocked_s09     | NONE (Blocked)        | `N/A`         | FAIL / N/A | 0/9         | **Reject** |
| RUN-10 | safe_review_s03 | gemini-3.5-flash-lite | `review_v2`   | PASS       | 0/9         | **Fix**    |
| RUN-11 | safe_review_s03 | openai/gpt-oss-120b   | `review_v2`   | PASS       | 0/9         | **Fix**    |

## 2. AI Attribution
| Tool / Model                               | Purpose                                           | Human Written / Reviewed Parts                                                                                                            |
| ------------------------------------------ | ------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| gemini-3.5-flash-lite, openai/gpt-oss-120b | Generate/Debug/Review Discount logic via Pipeline | Team designed guard/redact rules, versioned prompts, pure-Python JSON schema validator, Discount Test Oracle, CLI & peer-reviewed all PRs |