# T2.2 — LLM/RAG assistant (block B3)

Status: draft v0.1 (9 Dec 2026). Builds on the T2.1 schemas (`../t2.1`).

| Module | Does | Requirements |
|---|---|---|
| `llm.py` | `LLMClient` interface; `AnthropicClient` (Claude API, forced tool call, key from `ANTHROPIC_API_KEY`, two model tiers via `BERN_EASY_MODEL_EXTRACT/EXPLAIN`) | TREQ_01 |
| `extractor.py` | Message → `ProcessingRequestDraft`; Pydantic-validated, merged with earlier answers, one retry, missing fields computed by us; typed `ModuleError` if the LLM is down | FREQ_01, UREQ_01, R3 |
| `kb.py` | Section-aware chunks (source + version on every chunk), BM25, optional vector fusion (RRF), filter by program name | TREQ_02, FREQ_06 |
| `explainer.py` | Finding/BPE error → `Explanation` with citations; no relevant passage → LLM not called, says docs don't cover it; uncited answers downgraded | FREQ_06, UREQ_04 |

The LLM never decides pass/fail: explanations are always `ai_suggestion` (enforced by T2.1).

## Use

```powershell
pip install "pydantic>=2" pytest      # core + tests
pip install anthropic                 # only for real LLM calls
python -m pytest -q                   # 13 tests, no network, no API key
```

```python
from bern_easy_assistant import AnthropicClient, extract_request, HybridRetriever, load_corpus, explain
llm = AnthropicClient()
r = extract_request(llm, "Process MEDI on 26 Feb 2026, GPS+Galileo, 30 s")   # r.draft, r.missing_fields
kb = HybridRetriever(load_corpus("corpus", "5.4"))
e = explain(llm, kb, task_id="t1", about="V001", question="Why must the clock file match the day?")
```

## Knowledge base: the Bernese tutorial

`TERMINAL.pdf` (Bernese GNSS Software 5.4, *Tutorial: Processing Example, Introductory Course,
Terminal Session*, AIUB, Sept 2026, 150 pages) is ingested with:

```powershell
python scripts/ingest_pdf.py ../../TERMINAL.pdf bernese54_terminal_session   # needs pdftotext
```

This writes `corpus/bernese54_terminal_session.txt` (git-ignored, regenerated from the PDF). It gives
235 chunks in 54 numbered sections; citations read e.g. `3.2 Generate Orbit Files (PDF p. 34)`.
A query that names a program in capitals (ORBGEN, BIA2OSB) is automatically restricted to chunks
that mention it. Tests that need the text skip themselves when it has not been generated.

## Limits — read before relying on it

- **Never run against the real Claude API yet** (no key in this environment). Model IDs
  (`claude-haiku-5-5` / `claude-sonnet-5-5`) and the tool-call code are untested live.
- **It is the tutorial, not the full reference manual.** It covers the INTRO example workflow
  (orbits, clocks, bias, import, preprocessing, network solution, ambiguity resolution); program
  options, panels and error messages outside that example are not covered, and the assistant will
  say so. Add the reference manual / online help to `corpus/` for wider coverage.
- **Page numbers are PDF pages** (printed page numbers differ by about 11 because of front matter).
- **ChromaDB is not connected.** Retrieval is BM25 (+ any `Embedder` you pass). `ChromaVectorIndex`
  stores chunks with metadata but is untested and not wired in; embedding model → T5.2.
- **"Docs cover the question" is a rarity-weighted keyword threshold** (`MIN_COVERAGE = 0.6`), checked
  by hand on ~9 questions only: in-scope scored 0.69-1.0, out-of-scope 0.27-0.45. It is
  deliberately strict, so some answerable questions are refused (e.g. "why must the ERP file match the
  orbit" scores 0.43). Needs tuning on a real question set, ideally with a vector side.
- No retrieval-quality or extraction-accuracy evaluation yet (needed for the KPIs and T1.3).
