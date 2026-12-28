# JSON Schema Validation Report (4 Mandatory Error Types)
- Generated at: 2026-12-28T15:33:47

| Test Case        | Expected Error  | Detected Error  | Passed | Details                                                                            |
| ---------------- | --------------- | --------------- | ------ | ---------------------------------------------------------------------------------- |
| Syntax Error     | `syntax`        | `syntax`        | PASS   | Expecting property name enclosed in double quotes: line 1 column 2 (char 1)        |
| Missing Field    | `missing_field` | `missing_field` | PASS   | Missing required fields: ['code', 'confidence']                                    |
| Invalid Enum     | `enum`          | `enum`          | PASS   | Invalid value for 'task': invalid. Allowed values: ['generate', 'debug', 'review'] |
| Length Violation | `length`        | `length`        | PASS   | Field 'summary' length is 4. Expected: 10-500                                      |