# BERN-EASY — T4.1 File and Workflow Map

Version 0.1.1 · 2026-12-06 · 

**Scope:** study Bernese formats and map the workflow. This package provides research records for developers to read with Python. It does not generate PCF/STA/ABB, run BPE, parse scientific observations or download products.

**Selected research workflow:** the INTRO regional-network tutorial in *Bernese GNSS Software 5.4 Tutorial*, September 2026. A daily 2023-01-10 case is used to discuss the core. Multi-day repeatability and optional outputs are explicitly separated. This is not the installed full RNX2SNX.PCF, nor an executable reconstruction of it.

**Evidence status:** tutorial-backed descriptions, proposed project interfaces, and pending decisions are separate. No team-approval record was supplied; `team_confirmed_decisions` is intentionally empty. No Bernese run is claimed. Selecting this research example does not approve the production workflow.

## Start here

| File | Purpose |
| --- | --- |
| `docs/START_HERE.md` | Reading order and GitHub usage guide |
| `data/file_catalogue.json` / `.csv` | Canonical file-type catalogue / exported table |
| `data/workflow_map.json` | Research stages, inputs, outputs, dependencies, citations |
| `data/workflow_steps.csv` | Spreadsheet view of the same stages |
| `docs/file_catalogue.md` | Human-readable catalogue |
| `docs/workflow.md` | Human-readable flow map and diagram |
| `data/handoff_contract.json` | Proposed B2-managed hand-off fields; not an approved API |
| `examples/handoff_example.json` | Illustrative object; no real files or pass results |
| `docs/handoff.md` | Parameter, path and file-list explanation |
| `data/decisions.json` / `.csv` | Confirmed user scope, research choice, pending team decisions |
| `data/directories.csv` | Tutorial areas and unresolved runtime paths |
| `data/sources.json` / `.csv` | Provenance, hashes, page numbering and source locations |
| `references/team_reference_english.pdf` | User-provided original file reference |
| `scripts/read_map.py` | Standard-library reader and research-structure checker |

## Python usage

No third-party packages are required for the reader (Python 3.9+). From the repository root, enter `WP4/t4.1/` and run:

```bash
cd WP4/t4.1
python scripts/read_map.py summary
python scripts/read_map.py validate
python scripts/read_map.py list-files
python scripts/read_map.py file rinex_observation
python scripts/read_map.py list-steps
python scripts/read_map.py step S09
```

The script locates data relative to its own directory, so an absolute script path also works from another working directory. Unknown IDs and broken references produce errors. `validate` checks documentation structure, not scientific correctness or real file availability.

Read a table directly:

```python
import csv
import json
from pathlib import Path

root = Path('WP4/t4.1')  # run this example from the repository root
with (root / 'data/file_catalogue.json').open(encoding='utf-8') as f:
    catalogue = json.load(f)
observations = next(x for x in catalogue['files']
                    if x['file_type_id'] == 'rinex_observation')
print(observations['tutorial_path_example'])
print(observations['consumed_by'])

with (root / 'data/file_catalogue.csv').open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
# List-valued CSV cells are JSON arrays, not pipe/semicolon-separated lists.
print(json.loads(rows[0]['checks']))
```

## Interpretation rules

- Catalogue rows describe **file types/roles**, not files already received. The same suffix may have different roles (external and internal CLK; source and final CRD).
- `tutorial_path_example` is a naming illustration; it is not an existing file or live runtime path.
- Lists of stage inputs are research summaries, not exhaustive Bernese panel specifications. `required_when` and notes apply; do not require every listed file unconditionally.
- `depends_on` is a logical stage map, not PCF PID/WAIT, a production scheduling graph or instructions to execute programs.
- `X_*` IDs are explicitly named contexts outside mapped core stages, not executable programs. They make optional products/shared references and future integration visible without inventing steps.
- Multiple entries may refer to a single file family at different times (e.g. original and final CRD). Do not classify solely by extension.
- Team decisions require an actual approval record. User scope confirmation is not team approval.
- A checksum generated locally does not prove a file valid without appropriate comparison and further checks.

## GitHub hand-off

Repository location: `WP4/t4.1/`. T4.2 is in `WP4/t4.2/`, and T4.3 is in `WP4/t4.3/`. File paths in the table above are relative to this T4.1 folder; its internal `docs/` folder contains the package documentation and remains part of the structure. Review the content with the module leads before implementing it. The reader locates its data relative to the script.

For updates, edit the canonical JSON and regenerate the CSV/Markdown mirrors consistently; `validate` checks the JSON/CSV pair. Record reviewer and decision evidence when promoting a pending proposal. This package intentionally includes no account secrets, licensed Bernese software/scripts, actual GNSS inputs or fake scientific outputs.

## Remaining work at the boundary

T4.1 is a documentation/research submission for team review. The production workflow, operation ownership, mandatory inputs, real paths, acceptance thresholds and exact output set remain pending as recorded in `data/decisions.json`.

T4.2 will catalogue actual PCF variables and prepare reviewed templates. T4.3 will generate task configurations and integrate execution. Neither is claimed complete here.
