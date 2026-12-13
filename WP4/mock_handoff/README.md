# Preliminary Hand-off Test

Before T4.3 starts, can we spot a mismatch in the prepared file list and stop the hand-off? Can a separate test program read a valid mock package and return its status? This small offline test covers both questions. T4.3 implementation has not started.

This is the test plan. See [the recorded run](WP4_Mock_Report.md) for observations. The [simulation folder](simulation/) contains the runnable source and input examples. The ZIP is an optional standalone download.

## Where the cases come from

These are ten scenarios, not ten independent GNSS datasets. The WP4 test design defines the expected outcomes in the CASES table in run_demo.py before running the checks. The simulator is a separate Python process.

## What we used

| Source | Material | What we check |
|---|---|---|
| WP2 · T2.1 | ProcessingRequest.json, FileInventory.json and ValidationReport.json | Compare the requested date with five filenames and check that the conflicting file matches the blocking finding R010. |
| WP3 · Data Setup & QC | 16 filenames with paths for days 057 and 060 of 2026 in wp3_paths.json | Check whether the five WP2 names appear in the WP3 list. WP3 E10 illustrates the same error with dates reversed. Its files are not loaded. |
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

## Ten scenarios and expected outcomes

The baseline uses six synthetic JSON records dated 10 January 2023. BRST and MATE represent stations. ORBIT, CLOCK, ERP and BIAS represent supporting inputs. These small records carry identifiers and dates only. Cases 02 and 05–10 vary this baseline. Cases 03 and 04 use separate team examples.

| ID | Case | Input source and deliberate change | Expected behaviour |
|---|---|---|---|
| 01 | tutorial | Tutorial sequence and 22 T4.2 values with the six mock records | Read session 0100 and complete all 11 simulated steps. |
| 02 | template_swap | Use PCF.mock.tpl to change only the mock session to 0101 | Read back 0101 and complete the same steps. |
| 03 | wp2_block | Compare the five WP2 names with the WP3 list and check the WP2 finding | Identify F0003 as the wrong day and block launch under R010. |
| 04 | inconsistent | Pair the WP2 inventory with an artificially clear report in inconsistent.json | Reject failed or unchecked entries despite the clear report. |
| 05 | missing | Point the required CLOCK input to an absent file | Stop before launch. |
| 06 | empty_config | Send an empty configuration list | Reject the package before processing steps. |
| 07 | wrong_path | Point the BRST entry to a nonexistent directory | Report an input path error. |
| 08 | changed_config | Edit the mock PCF after recording its checksum | Reject the changed file. |
| 09 | step_error | Instruct the simulator to fail at PID 421 | Return the failed step and stop. |
| 10 | timeout | Make the simulator sleep for 20 seconds under a two-second limit | Terminate the child and report a timeout. |

Cases 09 and 10 exercise the response to an injected failure. They do not measure real Bernese failure rates. This suite is independent of the WP3 E01–E20 quality-control benchmark.

## Run from a checkout or CI

From the repository root, use Python 3.9 or later in a writable checkout.

```bash
python WP4/mock_handoff/simulation/run_demo.py
```

- [run_demo.py](simulation/run_demo.py) runs all ten cases. [mock_bpe.py](simulation/mock_bpe.py) runs as a child process. Keep [fixtures](simulation/fixtures/) beside both scripts.
- Each run creates a fresh `simulation/run_.../` folder. Read `report.md` for the summary or `results.json` for automated checks.
- For WP5, run the command above as a separate CI step. Exit code 0 means all expected outcomes matched. Any nonzero exit indicates a mismatch or a runner error. No ZIP extraction, Docker, credentials or Bernese installation is required.
- Case 03 shares the R010 clock-date example with the task overview. It reads a saved example offline. The suite does not call the web backend or process live tasks.

## Run on Windows

If you cloned the repository, open `WP4/mock_handoff/simulation/` and start at step 4. For the standalone download, start at step 1.


Use Python 3.9 or later. No extra packages or Bernese installation are needed.

1. **Download** [WP4_Mock_Handoff.zip](WP4_Mock_Handoff.zip) from the GitHub folder. Click the download icon on the file page.
2. **Extract** the ZIP. Right-click it, select **Extract All** and choose a writable location.
3. **Open the folder** named `mock_handoff`. Keep both Python files and the fixtures folder together.
4. **Double-click** `RUN_WINDOWS.bat`. It runs `run_demo.py` for you. Alternatively, run `python run_demo.py` in this folder.
5. **Check the results**. Wait for the final line, which shows the score and a new `run_...` folder. Open that folder and read `report.md`. [View the recorded run](WP4_Mock_Report.md).

## How to read the result

- **10/10** means all ten cases behaved as expected. A correct rejection counts as a pass. If a case fails, compare Expected and Observed in the report.
- Open `wp2_block/date_check.json` to see the five matches and the wrong-day ID. Open `wp2_block/blocked.json` for the reason.
- The simulator writes events to `tutorial/events.jsonl`. The parent script reads those events and the process exit code, then saves the comparison in `results.json` and `report.md`. Compare the session value with `template_swap/events.jsonl` to see the change from 0100 to 0101.

Source snapshot [210356d](https://github.com/elenascalzo01/BERN-EASY_Interdisciplinary-Projects/tree/210356db395b183ed3203dd4a4bc1beba188ad91) covers WP2/t2.1/examples, WP3/RINEX, WP3/Products, WP4/t4.1/data and WP4/t4.2/data. The test does not inspect GNSS measurements, run Bernese or verify native configurations.
