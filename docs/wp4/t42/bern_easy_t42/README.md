# BERN-EASY — T4.2 Catalogue and Template Draft

Version 0.1.0-draft | 2026-12-07 | Owner: Owner

**Status: documentation draft. No executable Bernese templates are included.**

Start with `docs/T42_working_draft.md`. This package turns the T4.2 work plan into editable, Python-readable initial deliverables. It includes 22 tutorial-documented PCF variables, 7 conceptual STA/ABB fields, 8 candidate application mappings, a missing-reference register, three non-executable template specifications and nine planned checks.

## File guide

| Path | Purpose |
| --- | --- |
| docs/T42_working_draft.md | Detailed purpose, sequence, deliverables and exit checks. |
| docs/T41_review.md | Targeted improvements to the available T4.1 research version. |
| data/baseline_case.json | Research candidate and unresolved operational baseline. |
| data/reference_register.csv | Missing actual reference materials and provenance fields. |
| data/pcf_variable_catalogue.json and .csv | Source-derived variables; unknown installed details stay blank. |
| data/station_field_catalogue.json and .csv | Conceptual fields to locate in real STA/ABB files. |
| data/application_parameter_mapping.json and .csv | Candidate app-to-native destinations, with limitations. |
| data/sources.json | Tutorial edition, hash, pages and source limits. |
| templates/*_skeleton_spec.json | Specifications for preparing templates, not native files. |
| templates/template_manifest.json | Explicitly unavailable native templates and compatibility flags. |
| verification/test_matrix.csv | Planned native checks, all unperformed or blocked. |
| docs/T42_to_T43_handoff.md | Release information versus task-specific inputs. |
| scripts/inspect_draft.py | Standard-library reader and draft consistency checks. |

## Use

Python 3.9+; no third-party dependency is needed.

```bash
python scripts/inspect_draft.py
```

This checks draft structure and JSON/CSV consistency. It does not parse RINEX, render native files or run Bernese. CSV uses UTF-8 with BOM; JSON and Markdown use UTF-8.

## Repository placement

Proposed dedicated folder: `docs/wp4/t42/`. This package has not been uploaded to GitHub by this creation step. The shared project README and T4.1 folder have not been edited.

## Evidence rules

Tutorial facts, project proposals and unresolved actual-file details remain distinct. Example values are not approved defaults. Null paths and blank field locators are missing information, not valid runtime values. Native template compatibility requires actual reference files and comparison; runtime verification requires execution evidence.
