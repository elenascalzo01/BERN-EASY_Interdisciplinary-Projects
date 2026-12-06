# How to use this T4.1 package

This research package has three views: CSV for browsing tables, JSON for Python, and Markdown for reading on GitHub.

## 1. Understand the file catalogue

Open `data/file_catalogue.csv` or `docs/file_catalogue.md`. Each row describes a file type in a particular role, including its purpose, internal format, source, example location, consuming and producing stages, applicability and tutorial references.

The 56 entries are file types and roles, not 56 downloaded files. A task may need only some of these types and may need several actual files of one type. Record received files in a separate task inventory.

## 2. Follow the workflow

Open `docs/workflow.md`. The research case is the INTRO regional-network tutorial. Multi-day repeatability and optional SINEX outputs are listed separately. This is a research choice, not an approved production scope or a reconstruction of the complete RNX2SNX.PCF.

Each stage records input IDs, programs, output IDs, dependencies and source pages. For example, `S09` consumes `rinex_observation` and related materials, uses RXOBV3, and produces `binary_observations`. Look up those IDs in the catalogue to find their roles and example locations.

Some programs update existing observations or produce reports rather than a new named file. Read the notes when an output list is empty. Shared references and optional inputs are not expanded into executable commands.

## 3. Distinguish evidence and decisions

| Status | Meaning |
| --- | --- |
| `tutorial_fact` | File or program relationship supported by a tutorial reference |
| `package_research_choice` | Research case selected for this package; not team approval |
| `proposal_pending_team_review` | Proposed project interface requiring team review |
| `pending_team_confirmation` | Unresolved project scope, paths, strategy or responsibility |
| `user_confirmed_scope` | Requested T4.1 deliverable scope; not a team approval record |

No team approval record was supplied, so the list of approved team decisions remains empty.

## 4. Hand information to other modules

Read `docs/handoff.md` and `data/handoff_contract.json`. The hand-off includes task parameters, input inventory, file locations, original/copy provenance, check results and unresolved items. Agree the field names with the B2, B4 and B5 leads before implementing the interface.

`examples/handoff_example.json` illustrates the record structure. Its files are explicitly unverified. It contains no actual GNSS inputs or fabricated pass results. Its two-station request is not an approved network configuration with reference constraints.

## 5. Query and check with Python

From the package root, run `python scripts/read_map.py validate` to check IDs, source-page offsets, dependency cycles and table consistency. Use `file rinex_observation` or `step S09` to query an individual record.

The reader checks the research map. It does not parse real RINEX observations, generate PCF files or launch Bernese.

## 6. Use the repository copy

This package is located at `docs/wp4/t41/`. Start with its README, workflow and tables. T4.1 is a research baseline for review; variable templates in T4.2 and actual configuration generation and execution in T4.3 remain separate tasks.

## Field names in version 0.1.1

`purpose_en` and `title_en` replace the former Chinese-language field names. The JSON, CSV, readable maps and Python reader use the English names consistently.
