# Preliminary Hand-off Test — Recorded Results

**13 December 2026 · Linux · Python 3.12.16 · Offline simulation**

All 10 scenarios matched the [test plan](README.md). Two simulations completed normally. Three cases stopped before launch, four child processes returned the expected errors and one timed out. No Bernese process ran.

## Observations

| ID | Case | Observed event | Exit | Evidence from this run | Verdict |
|---|---|---|---|---|---|
| 01 | tutorial | MOCK_DONE | 0 | Read 0100 and completed 11 steps | PASS |
| 02 | template_swap | MOCK_DONE | 0 | Read 0101 and completed 11 steps | PASS |
| 03 | wp2_block | BLOCK_R010 | No launch | Five names matched. F0003 was for the wrong day. | PASS |
| 04 | inconsistent | BLOCK_INVENTORY | No launch | Rejected F0003 and F0005 | PASS |
| 05 | missing | MISSING_INPUT | No launch | Missing CLOCK stopped preparation | PASS |
| 06 | empty_config | CONFIG_SET | 12 | Rejected empty list | PASS |
| 07 | wrong_path | INPUT_PATH | 12 | Rejected missing BRST path | PASS |
| 08 | changed_config | CONFIG_CHANGED | 12 | Rejected checksum mismatch | PASS |
| 09 | step_error | INJECTED_421 | 21 | Completed 401, 411 and 412 before failure at 421 | PASS |
| 10 | timeout | TIMEOUT | Timed out | Started and was terminated by the parent | PASS |

## Evidence from the output files

Case 03 recorded the following in wp2_block/date_check.json.

```json
{
  "requested_day": "2026057",
  "matched_names": 5,
  "wrong_day": [
    "F0003"
  ]
}
```

The clock filename encoded 2026060. The request specified 2026057. The blocking report identified the same file. Case 04 used a deliberately inconsistent report and rejected the failed clock and unchecked bias entries.

The two normal runs recorded these configuration events in their respective events.jsonl files.

```jsonl
{"mode": "MOCK_ONLY", "event": "CONFIG_READ", "session": "0100", "variables": 22}
{"mode": "MOCK_ONLY", "event": "CONFIG_READ", "session": "0101", "variables": 22}
```

The result measures control flow and selected input checks only. It does not establish that the GNSS measurements are correct or that Bernese accepts the generated mock files.

Tested ZIP SHA-256 `8de7bbe4a7073eb234d59c209d8782d825465d5997029509664e50bf75d0e373`. The ZIP includes the original quick guide and summary. This page documents the separate rerun.
