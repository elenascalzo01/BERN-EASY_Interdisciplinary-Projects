# T2.1 — Architecture and JSON schema

Status: draft v0.1 (9 Dec 2026). Part of WP2 (AI Assistant & Interface).

Defines the data contracts between the BERN-EASY blocks B1-B7 so that T2.2 (LLM/RAG),
T2.3 (Streamlit), T2.4 (report view), T3.x (QC) and T4.x (config generation) can be built against
the same objects.

| Path | Content |
|---|---|
| `docs/architecture.md` | Blocks, interfaces, state machine, errors, workspace, REST proposal, traceability |
| `src/bern_easy_schema/models.py` | Pydantic v2 models: single source of truth |
| `schemas/*.schema.json` | JSON Schemas, **generated** (do not edit) |
| `examples/*.json` | Valid payloads from the WP3 test data (MEDI00ITA, DOY 057, seeded error E10) |
| `tests/test_models.py` | pytest suite (27 tests) |
| `scripts/export_schemas.py`, `scripts/make_examples.py` | Regenerate schemas / examples |

## Use

```powershell
pip install "pydantic>=2" pytest
python scripts/make_examples.py
python scripts/export_schemas.py
python -m pytest -q
```

Import in other modules: `from bern_easy_schema import ProcessingRequest, Finding, ...`
(add `WP2/t2.1/src` to `PYTHONPATH` until the package layout is agreed in T5.1).

## Decisions

Settled on 11 Dec 2026, see section 9 of `docs/architecture.md` (D1-D5): keep `products/`, keep the
REST paths, keep `erp` with a mapping to T4.1's `eop_external`, strategy allow-list until T4.2
publishes its list, adopt T4.1 v1.0 field names. The team can reopen any of them at CDR.
