# Preliminary Hand-off Test

Before T4.3 starts, can we spot a mismatch in the prepared file list and stop the hand-off? Can a separate test program read a valid mock package and return its status? This small offline test covers both questions. T4.3 implementation has not started.

## What we used

| Source | Material | What we check |
|---|---|---|
| WP2 · T2.1 | ProcessingRequest.json, FileInventory.json and ValidationReport.json | Compare the requested date with five filenames and check that the conflicting file matches the blocking finding R010. |
| WP3 · Data Setup & QC | A snapshot of RINEX and CODE product paths for days 057 and 060 of 2026, plus the E10 wrong-day example | Check whether the five WP2 names appear in the WP3 list. E10 illustrates the same error with the dates reversed. |
| WP4 · T4.1 and T4.2 | Hand-off fields and 22 tutorial variables | Check required fields in the inconsistent example and try changing one mock session value. |
| Bernese 5.4 Tutorial, PDF p. 89 | Eleven steps and their order | Simulate the sequence using separate 2023 sample inputs. |

**Example.** WP2 requests 26 February 2026 (day 057). All five filenames appear in WP3, but the clock file F0003 is for day 060. The expected result is to stop before launch. A file can exist and still be wrong for the task.

## Test workflow

```mermaid
flowchart TD
    A["Select a test case"] --> B{"Which inputs?"}
    B -->|WP2 and WP3| C["Compare request, filenames and validation findings"]
    C --> D["Record the mismatch and stop before launch"]
    B -->|Tutorial example| E{"Required sample files available?"}
    E -->|No| D
    E -->|Yes| F["Prepare a mock Campaign and configuration files"]
    F --> G["Start a separate Python simulator"]
    G --> H{"What happened?"}
    H -->|Completed| I["Read the 11 step events and completion status"]
    H -->|Failed| J["Read the error and exit code"]
    H -->|Timed out| K["Stop the process and record the timeout"]
    I --> L["Compare actual and expected results"]
    J --> L
    K --> L
    D --> L
    L --> M["Save the test report"]
```

## How to run on Windows

Use Python 3.9 or later. No extra packages or Bernese installation are needed.

1. **Download** [WP4_Mock_Handoff.zip](WP4_Mock_Handoff.zip) from the GitHub folder. Click the download icon on the file page.
2. **Extract** the ZIP. Right-click it, select **Extract All** and choose a writable location.
3. **Open the folder** named `mock_handoff`. Keep both Python files and the fixtures folder together.
4. **Double-click** `RUN_WINDOWS.bat`. It runs `run_demo.py` for you. Alternatively, run `python run_demo.py` in this folder.
5. **Check the results**. Wait for the final line, which shows the score and a new `run_...` folder. Open that folder and read `report.md`. [View the sample report](WP4_Mock_Report.md).

## How to read the result

- **10/10** means all ten cases behaved as expected. A correct rejection counts as a pass. If a case fails, compare Expected and Observed in the report.
- Open `wp2_block/date_check.json` to see the five matches and the wrong-day ID. Open `wp2_block/blocked.json` for the reason.
- The simulator writes events to `tutorial/events.jsonl`. The parent script reads those events and the process exit code, then saves the comparison in `results.json` and `report.md`. Compare the session value with `template_swap/events.jsonl` to see the change from 0100 to 0101.

The filename snapshot comes from team commit 210356db395b183ed3203dd4a4bc1beba188ad91. The test does not inspect GNSS measurements, run Bernese or verify native configurations.
