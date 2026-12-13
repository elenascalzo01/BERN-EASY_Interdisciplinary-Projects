# T2.2 — LLM/RAG assistant (block B3)

Status: draft v0.1 (9 Dec 2026). Builds on the T2.1 schemas (`../t2.1`).

| Module | Does | Requirements |
|---|---|---|
| `llm.py` | `LLMClient` interface; `AnthropicClient` (Claude API, forced tool call, key from `ANTHROPIC_API_KEY`, two model tiers via `BERN_EASY_MODEL_EXTRACT/EXPLAIN`) | TREQ_01 |
| `extractor.py` | Message → `ProcessingRequestDraft`; Pydantic-validated, merged with earlier answers, one retry, missing fields computed by us; typed `ModuleError` if the LLM is down | FREQ_01, UREQ_01, R3 |
| `RAG.py` | Section-aware chunks (source + version on every chunk), BM25 + ChromaDB vector search fused by reciprocal rank (RRF), filter by program name | TREQ_02, FREQ_06 |
| `explainer.py` | Finding/BPE error → `Explanation` with citations; no relevant passage → LLM not called, says docs don't cover it; uncited answers downgraded | FREQ_06, UREQ_04 |

The LLM never decides pass/fail: explanations are always `ai_suggestion` (enforced by T2.1).

## Use

```powershell
pip install "pydantic>=2" pytest      # core + tests
pip install anthropic chromadb        # real LLM calls / vector search
python -m pytest -q                   # 31 tests, no network, no API key, no model download
```

```python
from bern_easy_assistant import AnthropicClient, extract_request, build_retriever, explain
llm = AnthropicClient()
r = extract_request(llm, "Process MEDI on 26 Feb 2026, GPS+Galileo, 30 s")   # r.draft, r.missing_fields
# first call downloads Chroma's embedding model (~80 MB); omit chroma_path for keyword-only search
kb = build_retriever("corpus", "5.4 tutorial", chroma_path="chroma_db")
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
Program names are the 21 the tutorial itself introduces ("program GPSEST", `ORBGEN ("Menu>...")`);
a query that names one in capitals (e.g. ORBGEN) is automatically restricted to chunks that mention it.
(SATCLK2 and BIA2OSB are not picked up this way, so they get no filter, only the normal search.) Tests that need the text skip themselves when it has not been generated.

## Knowledge base: the Bernese 5.2 reference manual

`DOCU52.pdf` (*Bernese GNSS Software, Version 5.2*, AIUB, Nov 2015, 858 pages) is the only reference
manual available to the team; there is no 5.4 manual. It is ingested the same way:

```powershell
python scripts/ingest_pdf.py ../../DOCU52.pdf bernese52_manual
```

It gives about 2250 chunks in about 670 sections, labelled version `5.2 manual` (see `DOCUMENT_VERSIONS`
in `RAG.py`), so a citation shows which version it comes from, e.g. `5.4.3. Generation of Standard
Orbit Information (PDF p. 147)`. The chunker also handles this manual's style (`5.4.2.` headings with a
trailing dot, repeated running headers, `fi`/`fl` ligatures).

**Version mismatch:** the tutorial is 5.4 and the manual is 5.2. Menu paths, panels, options and
file names may differ between them, and the assistant does not reconcile them. Treat a 5.2 citation as
background, and check it against 5.4 before relying on it for a configuration.

## Evaluation

| What | Gold set | Run | Needs |
|---|---|---|---|
| Retrieval | `eval/retrieval_gold.json`: 31 questions with accepted sections (tutorial and manual), 5 unanswerable | `python eval/run_retrieval.py` (add `--chroma` for hybrid) | corpus, no network |
| Extraction | `eval/extraction_gold.json`: 24 messages incl. refusals to guess, an injected instruction, German, multi-turn, one invalid range | `python eval/run_extraction.py` | **API key** |

Code: `src/bern_easy_assistant/evaluation.py`; results go to `eval/results/`. A hit means the chunk lies in an
accepted section or one of its subsections. The gold sections were chosen from the corpus headings, by one
person, so the set is small and may be biased; add questions rather than trust the numbers blindly.

**Retrieval baseline, keyword search only (11 Dec 2026):** the right section is first for 61 % of the
questions, in the top 3 for 81 % and in the top 5 for 84 % (MRR 0.70). None of the 5 unanswerable questions
passes the gate. 5 questions are not found at all (e.g. "standard orbit files from precise orbit files"
returns 1.4 About this Document first), and one right answer is blocked by the gate. Not yet measured:
hybrid search with Chroma (`--chroma`, downloads an ~80 MB model).

**Extraction: not measured.** The harness is tested with a stand-in that returns the gold answers (it must
score 100 %) and one that invents values (it must be caught), but no real model has been run, because there is
no API key. The report gives field accuracy, exact drafts, invented values (`false_fill_rate`), correct
`missing_fields` and correct typed errors.

## Limits — read before relying on it

- **Never run against the real Claude API yet** (no key in this environment). Model IDs
  (`claude-haiku-5-5` / `claude-sonnet-5-5`) and the tool-call code are untested live.
- **The 5.2 manual is an older version** (see above). The 5.4 tutorial covers the INTRO example workflow
  (orbits, clocks, bias, import, preprocessing, network solution, ambiguity resolution); program
  options and panels outside it come only from the 5.2 manual, and error messages are covered in
  neither, so the assistant will say so for those.
- **Page numbers are PDF pages** (printed page numbers differ by about 11 because of front matter).
- **ChromaDB is connected but only run locally.** It uses Chroma's default embedding model
  (all-MiniLM-L6-v2, ONNX, ~80 MB downloaded once to `~/.cache/chroma`, runs locally, no API key).
  The index persists in `chroma_db/` (git-ignored); `sync` embeds only new or changed chunks.
  Not yet run as a Docker service (T5.2), and the embedding model was not chosen on measured
  accuracy. Unit tests use a toy embedding function, so the real model is only covered by the
  manual check below.
- **The "docs cover the question" gate is heuristic.** Keyword coverage >= 0.6 (`MIN_COVERAGE`,
  rarity-weighted) or vector similarity >= 0.40 (`MIN_SIMILARITY`) opens it; then the model must
  answer from the passages or reply `NOT_COVERED`. Checked by hand on 14 questions only: on-topic
  similarity 0.41-0.63, off-topic 0.13-0.26. Similarity measures topic, not answerability: "how do I
  fix a truncated RINEX file" scores 0.51 though the tutorial does not explain it, so that case relies
  on the model replying `NOT_COVERED`, which is untested with the real API.
- **Retrieval ranking is not tuned on the larger corpus.** With the manual added, keyword search alone
  often ranks the right section 2nd-5th, not 1st (e.g. "standard orbit with ORBGEN" finds 5.4.3 only
  within the top 5), and "how do I fix a truncated RINEX file" now scores coverage 0.69 (the manual
  mentions the words widely), so that case is no longer stopped by the keyword gate and relies on the
  model replying `NOT_COVERED`. The vector side (Chroma) has not been run on the manual.
- Retrieval is measured (keyword only, see above); extraction accuracy is not, until a key is available.
