# WP4 | Early hand-off feasibility test

**T4.2 verification for T4.3.** This offline test asks whether a Python launcher can pass a prepared folder to a second process, read its progress and handle failures. T4.3 owns the actual Bernese connection. The test does not require Bernese or a licence.

## Run on Windows

1. Download [WP4_Mock_Handoff.zip](WP4_Mock_Handoff.zip) and extract the entire ZIP into a writable folder.
2. Open the extracted `mock_handoff` folder. Keep the two Python files and fixtures together.
3. With Python 3.9 or later installed, double-click **RUN_WINDOWS.bat**. Alternatively, open a terminal in this folder and run `python run_demo.py`. No pip packages are needed.
4. Wait for the timeout test to finish. The final line prints the number of matches and the new output folder. Press any key to close the Windows console.
5. Open that folder's **report.md** for the test table. Each run creates a new folder. [View the recorded example](WP4_Mock_Report.md).

## How the hand-off returns a result

```mermaid
flowchart TD
    A["Select test case"] --> B{"Input scenario"}
    B -->|WP2 negative example| C["Read blocking finding or conflicting inventory"]
    C --> D["Stop before launch and record reason"]
    B -->|Tutorial simulation| E{"Required stubs available?"}
    E -->|No| D
    E -->|Yes| F["Stage mock Campaign and write PCF, STA and ABB JSON"]
    F --> G["Write package with paths and checksums"]
    G --> H["Launch mock_bpe.py in a child process"]
    H --> I{"Outcome"}
    I -->|Accepted| J["Record 11 ordered step events and MOCK_DONE"]
    I -->|Rejected or interrupted| K["Record error or failed step"]
    I -->|Timeout| L["Parent stops child"]
    J --> M["Parent reads event log and exit code"]
    K --> M
    L --> N["Compare observed and expected outcomes"]
    M --> N
    D --> N
    N --> O["Save result JSON and Markdown report"]
```

## Read the evidence

| File inside the run folder | What to look for |
|---|---|
| `tutorial/INTRO_MOCK/package.json` | Input paths and hashes. The mock uses its own format and keeps real hand-off disabled. |
| `tutorial/events.jsonl` | START, CONFIG_READ for 0100, STEP_OK for each PID and MOCK_DONE. |
| `template_swap/events.jsonl` | The child reads 0101 after one mock session change. Compare both PCF.mock.json files. |
| `step_error/events.jsonl` | Three steps complete before the injected failure at 421. |
| `wp2_block/blocked.json` | R010 from the supplied report stops preparation. No child is launched. |
| `results.json` | Expected and observed outcomes for every case, including exit codes. |

Child exit 0 means mock completion, 12 means a rejected package and 21 means the injected step failure. Timeout has no normal exit code. The launcher returns 0 when all expectations match and 1 if any case differs. A correctly rejected case passes the test.

## Scope and sources

- Bernese 5.4 Tutorial, TERMINAL.pdf, PDF pp. 88–91. The control table on p. 89 supplies 11 step names and wait order. The worker simulates them serially. It does not execute scientific programs or model parallel workers.
- WP4 T4.2 supplies 22 tutorial values. The test uses two station stubs and four product stubs. The template uses Python string.Template and mock JSON. Native files, Jinja2, WP3 measurements and real Bernese logs remain untested.
- WP2 T2.1 examples supply the separate 2026 negative case. The inconsistent fixture pairs an empty validation report with failed or unchecked inventory entries. The test consumes existing findings and does not perform GNSS quality control.
- Team snapshot 210356db395b183ed3203dd4a4bc1beba188ad91. This standalone test does not connect to the live backend or launch licensed BPE.
