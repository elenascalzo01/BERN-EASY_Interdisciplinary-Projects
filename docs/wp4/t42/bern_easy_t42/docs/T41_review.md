# T4.1 review and next improvements

Review date: 2026-12-07. Scope: the available local English T4.1 package; the current remote branch was not fetched for this review.

## Keep

Keep the file-role catalogue, source/page links, stage graph, explicit conditional inputs and unverified example. These are useful research deliverables. The existing structural checker passed on this date; this does not establish native format compatibility or a successful scientific run.

## Add before calling the operational baseline complete

| Priority | Current location | Add or clarify | Completion evidence |
| --- | --- | --- | --- |
| 1 | data/decisions.json | Agree one exact production workflow and record reviewer/date; retain the research case separately. | Actual decision record, not inferred approval. |
| 1 | data/directories.csv | Register real host/application/Bernese paths and access permissions. | Directory observation and tested mapping. |
| 1 | New actual-input manifest | Separate actual file instances from the existing 56 type/role entries. | Filename, origin, coverage, hash, path and receipt/validation state for a real task. |
| 1 | data/workflow_map.json and docs/workflow.md | Compare stages with the actual PCF scripts, PID/WAIT and option directories. | Reviewed stage-to-PCF mapping. |
| 2 | Conditional input notes | Resolve which products/models are required for the selected options. | Panel/script/rule evidence and reviewer. |
| 2 | data/handoff_contract.json | Agree field names and ownership with backend/preparation/validation developers. | Receiver review and representative real inventory. |
| 2 | docs/validation_report.md | Record source review, actual file inspection and runtime results separately. | Check-specific evidence; never infer a pass from file creation. |

## Correct or remove

Do not present tutorial paths as server locations, GRE as the application's final system support, or the research stage graph as runnable PCF logic. Remove duplicated narrative if it merely repeats the catalogue, but retain provenance and limitations. Update JSON/CSV/document mirrors together. The current README is suitable as a research overview; it does not need new runtime claims.

T4.1 is not made more complete by adding an invented PCF. T4.2 supplies reviewed construction rules; T4.3 implements task generation and hand-off.
