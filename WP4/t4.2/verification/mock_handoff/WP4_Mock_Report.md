# Preliminary Hand-off Test — Results

**10/10 expected outcomes observed.**

Python subprocess simulation only. No Bernese launch, native file acceptance or GNSS solution.

| Case | Expected | Observed | Child started | Exit | Verdict |
|---|---|---|---|---|---|
| tutorial | MOCK_DONE | MOCK_DONE | True | 0 | PASS |
| template_swap | MOCK_DONE | MOCK_DONE | True | 0 | PASS |
| wp2_block | BLOCK_R010 | BLOCK_R010 | False | - | PASS |
| inconsistent | BLOCK_INVENTORY | BLOCK_INVENTORY | False | - | PASS |
| missing | MISSING_INPUT | MISSING_INPUT | False | - | PASS |
| empty_config | CONFIG_SET | CONFIG_SET | True | 12 | PASS |
| wrong_path | INPUT_PATH | INPUT_PATH | True | 12 | PASS |
| changed_config | CONFIG_CHANGED | CONFIG_CHANGED | True | 12 | PASS |
| step_error | INJECTED_421 | INJECTED_421 | True | 21 | PASS |
| timeout | TIMEOUT | TIMEOUT | True | - | PASS |

A PASS on a negative test means the expected failure was caught.
The timeout case terminates the child. No normal exit code is expected.
See tutorial/events.jsonl for the ordered control trace and step_error/events.jsonl for the injected stop.
