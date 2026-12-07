# T4.2 initial working draft

Version 0.1.0-draft | 2026-12-07 | Owner: Owner

## 1. Purpose and boundary

Turn T4.1 file/workflow research into a field catalogue and controlled PCF, STA and ABB construction rules. T4.2 answers: which values can change, where do they go, where do they come from, and how is the expected native format preserved? T4.3 later uses the reviewed rules with actual task inputs to generate and deliver configurations.

This draft is Python-readable research material. It contains no executable Bernese template and does not implement the generator or launcher. No actual installed PCF, STA, ABB, option directory or script bundle was supplied. Missing material is registered rather than fabricated.

## 2. Research baseline

The candidate is the INTRO regional-network tutorial, with 2023-01-10 as a daily example. That is a research choice, not team approval of an operational workflow. The tutorial's TUTORIAL.PCF is an ambiguity-resolution subset; it is not the full daily chain. Outside the course environment the tutorial discusses using RNX2SNX with appropriate script selections and variable adjustments. The exact installed reference must be chosen and inspected. [S1, printed 84-86 / PDF 88-90.]

## 3. What the three file families do

| Family | Role | What a template must preserve |
| --- | --- | --- |
| PCF | Describes BPE scripts/control conditions and native variables. Scripts and options determine actual processing behavior. | Script sequence, dependencies, native variable syntax and verified expressions. |
| STA | Supplies trusted station information used to verify or reconcile observation headers. | Actual version, sections, record layout, conventions and applicable history. |
| ABB | Links station names to unique abbreviations used for Bernese observation filenames. | Verified identity links, native layout and abbreviation uniqueness. |

A PCF does not contain all observation measurements. A filename stem is not a full path. A STA file is not independent validation if all of its information was simply copied from the same unverified RINEX header. [S1, printed 11 / PDF 15.]

## 4. Step 1: collect real references

Obtain the selected PCF, its README, option directories, referenced scripts or read-only access, compatible STA/ABB records, baseline inputs and execution environment record. Register exact paths, versions, SHA-256 and redistribution permission in reference_register.csv. Preserve references unchanged; commit only material authorized for redistribution. The register currently says not_supplied, not received.

Exit: the reference case is identifiable. File-compatible templates remain blocked if the actual native files are absent.

## 5. Step 2: catalogue native PCF variables

The current catalogue transcribes 22 variables from the tutorial PCF figure. Each has a source page, example value, meaning and proposed edit policy. The CSV and JSON represent the same records. The native locator, consumer, allowed values, units and rendering rule are intentionally blank until verified.

For each real variable: locate its definition; trace the scripts/panels that consume it; determine whether it is overridden; record accepted values and failure conditions; then classify it as a supported replacement, a derived value or a locked setting. A documented default is not automatically an approved application default.

Do not make model selections or ambiguity thresholds editable merely because they occur in the catalogue. Source comments mention system letters but do not prove support for the complete application workflow. Preserve native date expressions until their actual evaluation stage is understood.

Exit: a developer can locate and explain each supported replacement in the exact reference.

## 6. Step 3: map application parameters

Use application_parameter_mapping.json/csv to connect confirmed request parameters to native destinations. Stations, dates, satellite systems, sampling and strategy are application concepts. They do not all map to one PCF variable each.

Example: satellite_systems may affect V_SATSYS, but the actual input data, downstream programs and ambiguity settings must also be compatible. observation_period may enter launcher arguments and multiple selections; the exact destination is still pending. Do not invent V_STATION or similar names as native fields.

Exit: every exposed parameter has a trusted source, native destination, formatting rule and validation behavior. Unsupported mappings remain explicit blockers.

## 7. Step 4: catalogue STA fields

Inspect a real compatible STA file. Record exact sections, record types, field locations, date syntax, widths and units. Identify trusted station identity and equipment information applicable to the processing interval. Check antenna-height reference conventions and model compatibility. The seven conceptual STA/ABB entries in this package identify research targets; they are not native record definitions.

Prefer selection/reuse of reviewed records initially. If a date crosses an equipment change, identify all applicable intervals. If trusted metadata is unavailable, record the blocker rather than asking AI to invent it.

Exit: native layout and record-selection rules are documented and checked against actual examples.

## 8. Step 5: catalogue ABB fields

Inspect the actual station-name and abbreviation fields. The tutorial documents unique four- and two-character abbreviations. Establish the exact accepted format, case and namespace from the reference. Confirm aliases link the request, RINEX identity and STA record to the same station. Detect collisions instead of silently assigning a new identity.

Exit: reviewed identity mapping, collision policy and format-compatible reuse or writing rules.

## 9. Step 6: prepare controlled skeletons

Start with a separate copy of the real reference, not a reconstructed PDF figure. Allow only reviewed replacements. Preserve control logic, fixed scientific settings and native layout. For fixed-field station records, use a verified format-aware approach when generic substitution is unsuitable.

The three *_skeleton_spec.json files currently describe the work still required. They are specifications, not native templates. Their native_template_path is null and their replacement allowlists are empty. Once actual files have been inspected, add compatible skeletons or approved reuse rules, point the manifest to them, and attach provenance and comparison evidence.

Jinja2 placeholders are application-layer substitutions. Native Bernese variables and environment/date symbols are a different layer; do not replace them indiscriminately.

Exit: each skeleton has a reference, version, replacement allowlist, locked settings and verified formatting rules.

## 10. Step 7: verify and record outcomes

Use verification/test_matrix.csv. Compare a baseline rendering against the actual reference; change one supported parameter and inspect only the intended differences; test missing parameters, station-history problems, abbreviation collisions, path/dependency failures and symbol/layout preservation. Native rendering is not implemented in this initial draft, so these checks are not claimed as passed.

A later smoke run needs Bernese access and must record acceptance, execution completion, logs and scientific result assessment separately. A ZIP export or successful JSON parse is not a successful Bernese run.

Exit: each relevant check has an actual outcome or an explicit blocker, with evidence locations.

## 11. Step 8: hand over to T4.3

Provide the reviewed template version, field catalogue, application mapping, native dependencies, supported scope, fixtures, evidence and unresolved blockers. At task time T4.3 also needs confirmed request parameters, prepared file inventory, validation decisions and a path mapping visible to Bernese. The T4.1 handoff record describes preparation/validation information; this T4.2 release describes reusable construction rules.

Exit: the receiving developer can identify what to copy/select/render, which values are required, which settings remain locked and when generation must be rejected.

## 12. Current progress and next actions

Completed now: source-based initial variable inventory, conceptual station-field inventory, candidate parameter mapping, missing-reference register, non-executable skeleton specifications, test plan and hand-off notes.

Next: (1) agree and obtain the exact real reference; (2) populate native locators, consumers and layout; (3) create limited compatible skeletons; (4) compare with the baseline and review with the receiving developer. Runtime verification remains open until actual execution evidence exists.

Source: data/sources.json records the inspected supplied tutorial edition and hash. Proposed catalogues, edit policies, filenames and acceptance checks are project design proposals, not quoted Bernese requirements or team-approved decisions.
