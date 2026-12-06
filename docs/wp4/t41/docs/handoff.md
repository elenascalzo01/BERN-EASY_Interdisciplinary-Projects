# Parameters, inventories and paths / 交接说明

Status: **proposal_pending_team_review**. Use the existing team schema names when agreed; this document specifies meaning rather than unilaterally replacing an API.

## Incoming information for B6

| Information | Required meaning | Where it comes from |
| --- | --- | --- |
| Task ID | Distinguish records/workspaces | B2 |
| Request | Stations, complete dates, systems, selected workflow, relevant settings and confirmation state | B2/B3 and user |
| Workspace mapping | App-visible directory and execution-visible path mapping | B2 / environment design |
| File inventory | Unique file ID, catalogue type ID, relative location, origin, receipt state and check state | B4 through B2 |
| Validation | Check ID, observed/expected values, status, severity, explanation and affected item | B5 / B2 |
| Outstanding items | Missing inputs, unfinished checks, unresolved configuration/environment | Respective module through B2 |

No PCF generation should be authorised by the illustrative example. The example includes deliberately unconfirmed parameters, unknown runtime paths and not-checked files.

## Actual file records versus catalogue records

`file_catalogue.json` says what a class of files means. A task inventory says which actual files were received for one task. Do not copy tutorial example paths into live records and assume those files exist.

For each real file, record its type, source, application-relative path, applicable station/time metadata where relevant, and actual check results. If a runtime path is not yet known, use null and an explicit unresolved state rather than a made-up path. Checksums are optional recorded evidence, not proof by themselves.

## Path example / 路径关系

The example relative path `campaign/RAW/BRST00FRA_20230100.RXO` is relative to the application's task workspace. It is not automatically `${P}/INTRO/RAW/...` in Bernese.

The integration design must choose whether to stage/copy the Campaign, mount the same directory, or use a remote transfer. It must then resolve references under the actual run account. Merely concatenating a relative path does not check existence, permissions or scientific suitability.

Different environments may expose the same prepared file under different roots. B6 should receive enough information to create correct references; B7 must use the agreed mapping. Actual deployment and BPE invocation are T4.3/integration work, not implemented in this package.

## Proposed outgoing information from B6

- Campaign location and generated/reused configuration inventory.
- Workflow/reference configuration version and confirmed task parameters used.
- Configuration-check findings and unresolved required references.
- Explicit readiness for hand-off, not an inferred Bernese run success.

T4.2 specifies actual variable names, allowed values and template structures. T4.3 produces/validates actual task configurations. This T4.1 package describes the dependency boundary only.

## Responsibilities to confirm

- Which component copies/decompresses/imports each file, avoiding duplicate B4 and BPE operations.
- Which checks run before generation, and which recheck newly generated settings/references.
- Which inputs are optional under each processing option.
- What blocks readiness when a required check could not run.
- How task statuses, logs and final output manifests link to the same task ID.
