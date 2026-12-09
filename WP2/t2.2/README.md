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

## Limits — read before relying on it

- **Never run against the real Claude API yet** (no key in this environment). Model IDs
  (`claude-haiku-5-5` / `claude-sonnet-5-5`) and the tool-call code are untested live.
- **The Bernese manual is not in the repo.** `corpus/` holds two T4.1 documents
  (workflow, file catalogue) as a stand-in. Ingest the manual (licence permitting) with
  `load_corpus`; the section-aware chunker assumes markdown headings, so a PDF needs converting first.
- **ChromaDB is not connected.** Retrieval is BM25 (+ any `Embedder` you pass). `ChromaVectorIndex`
  stores chunks with metadata but is untested and not wired in; embedding model → T5.2.
- The "docs cover the question" test is a keyword-coverage threshold (`MIN_COVERAGE = 0.34`),
  not tuned on real questions.
- No retrieval-quality or extraction-accuracy evaluation yet (needed for the KPIs and T1.3).
