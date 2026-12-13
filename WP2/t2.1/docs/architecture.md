# BERN-EASY — Architecture and JSON schema (T2.1)

Status: draft v0.1, 9 Dec 2026, for team review before CDR (21/12).
Baseline: SysReq v2 (frozen at SRR) and PDR v1 (30/11). Nothing here changes a requirement;
it fixes the **contracts** the PDR left open. Open items were settled in section 9 (decisions D1-D5, 11 Dec 2026); the **[PROPOSAL]** marks below are now **[DECIDED]** unless section 9 says otherwise.

## 1. Blocks and responsibilities

| Block | Role | Calls / is called by | Main requirements |
|---|---|---|---|
| B1 Web UI (Streamlit) | Chat, upload, task page, validation report | calls B2 only (REST) | UREQ_01-04 |
| B2 Backend & orchestrator (FastAPI) | Task state, sequencing, retries, storage | calls B3-B7; **only** orchestrator | FREQ_10, TREQ_03/04 |
| B3 AI assistant (Claude API + ChromaDB) | Extract request, explain findings (RAG) | called by B2 | FREQ_01, 06, 08, TREQ_01/02 |
| B4 Data & RINEX | Check, decompress, rename, fetch products, inventory | called by B2 | FREQ_02, 03, TREQ_05/10 |
| B5 Rule engine | Deterministic checks from the rule catalogue | called by B2 | FREQ_03, 05, TREQ_06 |
| B6 Config generator (Jinja2) | Campaign tree, PCF / STA / ABB / panels | called by B2 | FREQ_04, 09 |
| B7 Bernese hand-off | Write to `$P`, start BPE, read logs, ZIP fallback | called by B2 | FREQ_07, 08, UREQ_05/06 |

Rule: modules never call each other. Every result goes back to B2, which stores it in the
`TaskRecord` and decides the next step. This is what makes "pause and retry from the affected
step" (FREQ_10) possible.

## 2. Data objects on each interface

All defined in `src/bern_easy_schema/models.py`; JSON Schemas in `schemas/`; valid examples in
`examples/`.

| # | From → To | Trigger | Object (schema) | Notes |
|---|---|---|---|---|
| 1 | B1 → B2 | user sends message/files | `TaskRequest` | REST POST, JSON + upload |
| 2 | B2 → B3 | new chat message | (message) → `ProcessingRequestDraft` | LLM tool-call output, all fields optional |
| 3 | B2 → B4 | user confirms | `ProcessingRequest` → `FileInventory` | confirmed request must be complete |
| 4 | B2 → B5 | inventory complete | `FileInventory` → `ValidationReport` | rule IDs from the T3.3 catalogue |
| 5 | B2 → B6 | no blocking findings | `HandoffToB6` → `CampaignPackage` | aligned with the T4.1 hand-off contract |
| 6 | B2 → B7 | user confirms run | `CampaignPackage` → `JobStatus` | |
| 7 | B2 → B3 | finding or BPE error | `Explanation` | RAG answer with citations |
| 8 | any → B2 | failure | `ModuleError` | typed, see §4 |

`TaskRecord` is the aggregate B2 persists (SQLite/PostgreSQL, TREQ_03) and returns to B1.

### Rules enforced by the schema (not by convention)

| Rule | Where | Requirement |
|---|---|---|
| Unknown fields are rejected (`extra="forbid"`) | all models | catches LLM tool-output typos |
| A request leaves DRAFT only as a complete `ProcessingRequest` with `confirmed_by_user: true` | `ProcessingRequest` | FREQ_01, risk R3 |
| `rule_verified` finding needs a rule ID (`R###`); `ai_suggestion` must not have one and **cannot be `blocking`** | `Finding` | UREQ_04; "LLM never decides pass/fail" |
| `can_continue` is false while any blocking finding has result `failed` | `ValidationReport` | FREQ_05 |
| `HandoffToB6` cannot be built while blocking findings are open | `HandoffToB6` | PDR data flow |
| `ready_for_handoff` impossible with blocking findings or without a campaign path | `CampaignPackage` | FREQ_04 |
| Paths are workspace-relative (no drive, leading `/`, or `..`) | `RelativePath` fields | TREQ_04 (per-user separation) |
| `runtime_path` / `bernese_root` stay `null` until confirmed in the real environment | `FileRecord`, `WorkspaceInfo` | T4.1/T4.2 evidence rules |
| An explanation claiming documentation coverage needs ≥ 1 citation; otherwise it must say docs do not cover it | `Explanation` | FREQ_06 |
| `not_checked` is a distinct result from `passed` | `CheckResult` | FREQ_03, FREQ_05 |

## 3. Task state machine (B2)

```
DRAFT → CONFIRMED → PREPARED → VALIDATED → GENERATED → RUNNING → DONE
  ↑         ↑           ↑          ↑           ↑          │
  └─────────┴───────────┴──────────┴───────────┴── FAILED ←┘  (any state can fail)
```

| State | Entered when | Produced by |
|---|---|---|
| DRAFT | task created / request incomplete | B3 + Pydantic |
| CONFIRMED | complete `ProcessingRequest`, user confirmed | user |
| PREPARED | `FileInventory` complete | B4 |
| VALIDATED | `ValidationReport` has no failed blocking finding | B5 |
| GENERATED | `CampaignPackage.ready_for_handoff` | B6 |
| RUNNING | user confirmed the run | B7 |
| DONE | BPE finished (or ZIP delivered) | B7 |
| FAILED | any `ModuleError` | any |

Retry rule (FREQ_10): `FAILED` stores `failed_step` (the state it failed in) and may only resume
at that state, never "from scratch" and never skipping ahead. Back-edges (e.g. VALIDATED →
PREPARED) let the user fix inputs and re-run. Implemented by `TRANSITIONS` and
`TaskRecord.move_to()`; tested in `tests/test_models.py`.

## 4. Errors

| `ErrorCode` | Module | Response |
|---|---|---|
| `request_incomplete` | B3 + Pydantic | B2 asks the user; stays DRAFT |
| `file_missing_or_corrupt` | B4 | file flagged; user re-uploads or drops the station |
| `blocking_rule_violation` | B5 | stop before B6; finding + explanation shown |
| `template_render_error` | B6 | FAILED at step, no partial package |
| `bpe_step_error` | B7 | a few retries, then manual fields; rule checks still run |
| `llm_unavailable` | B2 | manual-entry fallback; deterministic core unaffected |
| `invalid_transition` | B2 | rejected, state unchanged |

## 5. Workspace layout (per task)

```
workspace/<task_id>/
  uploads/    raw user files, never edited
  rinex/      checked, renamed RINEX (B4)
  products/   orbits, clocks, ERP, biases (B4)   [DECIDED D1]
  campaign/   Bernese tree (B6)
  logs/       BPE + app logs (B7)
  export/     ZIP fallback
```

Stored on a Docker volume. B2 creates the folder and passes only its path to modules.
`[DECIDED D1]` `products/` is separate from `rinex/` because the PDR lists only `rinex/`, while
orbits/clocks/ERP/biases are not RINEX; if the team prefers one folder, only the `relative_path`
values in examples change.

## 6. REST surface (B1 → B2) — **[DECIDED D2]**

| Method & path | Body → Response | Purpose |
|---|---|---|
| `POST /tasks` | `TaskRequest` → `TaskRecord` | new task / chat message |
| `POST /tasks/{id}/messages` | `TaskRequest` → `TaskRecord` (+ follow-ups) | continue chat (B3) |
| `POST /tasks/{id}/files` | multipart → `FileInventory` | upload (FREQ_02) |
| `POST /tasks/{id}/confirm` | `ProcessingRequest` → `TaskRecord` | DRAFT → CONFIRMED |
| `POST /tasks/{id}/run` | `{from_state?}` → `TaskRecord` | run/retry dependent steps |
| `POST /tasks/{id}/start-bpe` | `{confirm: true}` → `JobStatus` | user confirms run (FREQ_07) |
| `GET /tasks/{id}` | → `TaskRecord` | status polling |
| `GET /tasks/{id}/report` | → `ValidationReport` | report page (FREQ_05) |
| `POST /tasks/{id}/explain` | `{about}` → `Explanation` | RAG explanation (FREQ_06) |
| `GET /tasks/{id}/export` | → ZIP | fallback package (UREQ_05) |

Long steps run as background tasks; B1 polls `GET /tasks/{id}` (PDR open choice, proposal).

## 7. Traceability

| Requirement | Covered by |
|---|---|
| UREQ_01 / FREQ_01 | `ProcessingRequestDraft`, `ProcessingRequest`, `follow_up_questions` |
| UREQ_03 / FREQ_05 | `ValidationReport`, `Severity`, `checks_not_completed` |
| UREQ_04 | `Finding.origin`, `Finding.affected / action` |
| FREQ_02 | `FileInventory`, `AcquisitionStatus` |
| FREQ_03 | `CheckResult.NOT_CHECKED`, rule IDs R001-R021 |
| FREQ_04 | `CampaignPackage.overwrite_confirmed`, `HandoffToB6` |
| FREQ_06 | `Explanation`, `Citation` |
| FREQ_07 / UREQ_05-06 | `JobStatus`, `fallback_zip` |
| FREQ_09 | `examples/` scenario; export of `CampaignPackage` for comparison |
| FREQ_10 | `TaskState`, `TRANSITIONS`, `failed_step` |
| TREQ_03 | `TaskRecord` |
| TREQ_05 | Pydantic v2 schema |
| TREQ_06 | rule engine stays outside the LLM (`Finding` constraints) |

## 8. Alignment with other work packages and open points

- **WP3 (T3.3):** `Finding.rule_id` uses the catalogue IDs `R001`-`R021`; severities
  `blocking / warning / info` match `rule_catalogue.xlsx`. The example uses seeded error E10 → R010.
  Open: the WP3 README says 25 rules, but `rule_catalogue.xlsx` currently holds 21 (R001-R021).
- **WP4 (T4.1 hand-off contract v1.0, still "proposal_pending_team_review"):** `HandoffToB6` and
  `FileRecord` cover its fields (`task_id, request, workspace, inventory, validation,
  contract_status`; `file_id, relative_path, runtime_path, source_kind, acquisition_status,
  check_status, checksum, source_reference, notes`). Differences, to agree with T4.2/T4.3:
  `file_type` is an enum here (T4.1 uses catalogue IDs such as `rinex_observation`, `precise_orbit`);
  T4.1 has `eop_external` while this schema uses `erp`, to match the CODE `*_ERP.ERP` product name.
- **T2.2 (LLM/RAG assistant):** B3 must return `ProcessingRequestDraft` through a Claude tool call
  whose input schema is `schemas/ProcessingRequestDraft.schema.json`.
- **Strategy identifiers:** `strategy` is a free string until T4.2 fixes the list of reviewed
  strategies; it must become an enum then.
- **Not covered:** authentication payloads, DB table design (SQL), Docker Compose layout (T5.2).

## 9. Decisions (11 Dec 2026)

Settled so WP2, WP3, WP4 and WP5 can build against one version. Each can be reopened at CDR; the
"Revisit if" column says what would trigger that.

| # | Question | Decision | Why | Revisit if |
|---|---|---|---|---|
| D1 | `products/` folder | **Keep** `products/` next to `rinex/` | WP3 test data already uses `products/` beside `rinex_unpacked/`; orbits/clocks/ERP/biases are not RINEX | B6 needs a single input folder (only `relative_path` values change) |
| D2 | REST paths | **Keep** the table in section 6 | Already implemented by the backend and used by the T2.3 UI; polling for long steps | T5.1 chooses a different framework convention |
| D3 | `erp` vs `eop_external` | **Keep `erp` in the T2.1 schema; B2 maps to the T4.1 catalogue ID when building `HandoffToB6`** | The schema enum is a coarse user-facing family; T4.1 IDs are finer (`eop_external` vs `eop_bernese`). The mapping below is the single translation point | T4.2/T4.3 want the schema to carry catalogue IDs directly |
| D4 | Strategy ID list | **Free string checked against a server-side allow-list (config file), initial value `baseline_daily` only.** Becomes an enum when T4.2 delivers its reviewed list | The list is T4.2's to define; inventing more would put processing logic in WP2 | T4.2 publishes its list |
| D5 | Final T4.1 hand-off contract | **Adopt T4.1 v1.0 field names as they are** (`HandoffToB6` already matches) and treat differences as mapping, not as schema changes | T4.1 is still `proposal_pending_team_review`; WP2 must not block on it | T4.1 changes field names |

Mapping `FileType` to T4.1 `file_catalogue.json` IDs (used by B2 at hand-off):

| `FileType` | T4.1 catalogue ID |
|---|---|
| `rinex_observation` | `rinex_observation` |
| `rinex_navigation` | `rinex_navigation` |
| `precise_orbit` | `precise_orbit` |
| `satellite_clock` | `clock_external` |
| `erp` | `eop_external` |
| `bias` | `bias_external` |
| `station_info` | `station_info` |
| `abbreviation` | `abbreviations` |
| `pcf` | `pcf` |

The mapping lives in code as `FILE_TYPE_TO_CATALOGUE_ID`. `FileRecord.file_type_id` / `FileRecord.to_t41()` and
`HandoffToB6.to_t41()` produce the exact T4.1 field names (`systems`, `sampling_seconds`, `workflow_id`,
`application_root`, `execution_root`, ...), so B2 renames in one place and T4.3 can be written against T4.1 alone.
Tests check the IDs against `WP4/t4.1/data/file_catalogue.json` and the field names against `handoff_contract.json`.

Other `FileType` values (e.g. `panel`) have no catalogue entry yet and are not handed to B6 until T4.2 adds one.
