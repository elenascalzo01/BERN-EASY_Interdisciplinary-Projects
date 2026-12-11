import sys
from datetime import date

import pytest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bern_easy_assistant import (  # noqa: E402
    HybridRetriever, LLMUnavailable, chunk_markdown, chunk_pdf_text, explain, extract_request, load_corpus,
)
from bern_easy_schema import ErrorCode, GnssSystem, ProcessingRequestDraft  # noqa: E402


class FakeLLM:
    def __init__(self, tool=None, text=""):
        self.tool, self.reply, self.calls = tool, text, []

    def tool_call(self, **kw):
        self.calls.append(kw)
        if isinstance(self.tool, Exception):
            raise self.tool
        t = self.tool.pop(0) if isinstance(self.tool, list) else self.tool
        return t

    def text(self, **kw):
        self.calls.append(kw)
        return self.reply


# ---- extraction ------------------------------------------------------------
def test_extract_partial_request_lists_missing_fields():
    llm = FakeLLM({"stations": ["MEDI"], "start_date": "2026-02-26", "end_date": "2026-02-26",
                   "gnss_systems": ["G", "E"], "sampling_interval_s": 30,
                   "follow_up_questions": ["Which strategy?"]})
    r = extract_request(llm, "MEDI on 26 Feb 2026, GPS+Galileo, 30 s")
    assert r.error is None
    assert r.missing_fields == ["strategy"]
    assert r.draft.gnss_systems == [GnssSystem.GPS, GnssSystem.GALILEO]
    assert r.draft.start_date == date(2026, 2, 26)
    assert llm.calls[0]["tool_name"] == "record_processing_request"


def test_missing_fields_not_trusted_from_llm_and_unknown_keys_rejected():
    llm = FakeLLM([{"missing_fields": []}, {"stations": ["TORI"]}])  # 1st invalid, retry ok
    r = extract_request(llm, "TORI")
    assert r.error is None and r.draft.stations == ["TORI"]
    assert "stations" not in r.missing_fields and len(llm.calls) == 2


def test_extract_merges_with_previous_draft():
    prev = ProcessingRequestDraft(stations=["MEDI"], sampling_interval_s=30)
    llm = FakeLLM({"strategy": "baseline_daily"})
    r = extract_request(llm, "use the daily baseline strategy", prev)
    assert r.draft.stations == ["MEDI"] and r.draft.strategy == "baseline_daily"


def test_invalid_output_twice_keeps_draft_and_reports_incomplete():
    prev = ProcessingRequestDraft(stations=["MEDI"])
    llm = FakeLLM({"stations": ["lowercase"]})
    r = extract_request(llm, "x", prev)
    assert r.error.code is ErrorCode.REQUEST_INCOMPLETE
    assert r.draft == prev


def test_llm_down_returns_typed_error_without_losing_draft():
    prev = ProcessingRequestDraft(stations=["MEDI"])
    r = extract_request(FakeLLM(LLMUnavailable("timeout")), "x", prev)
    assert r.error.code is ErrorCode.LLM_UNAVAILABLE and r.draft == prev


# ---- knowledge base --------------------------------------------------------
DOC = """# Orbits
## Standard orbits
ORBGEN converts the precise orbit file into a Bernese standard orbit. It needs the internal EOP.

## Clocks
SATCLK2 extracts satellite clocks from the precise orbit file.
"""


def test_chunks_keep_source_version_section_and_programs():
    cs = chunk_markdown(DOC, "workflow", "tutorial-5.4")
    c = next(c for c in cs if c.section == "Standard orbits")
    assert (c.document, c.version) == ("workflow", "tutorial-5.4")
    assert "ORBGEN" in c.programs


def test_bm25_finds_exact_program_name_and_filters_by_program():
    r = HybridRetriever(chunk_markdown(DOC, "workflow", "v"))
    hits = r.search("what does SATCLK2 do")
    assert hits[0].chunk.section == "Clocks"
    assert all("ORBGEN" in h.chunk.programs for h in r.search("orbit", program="ORBGEN"))


def test_vector_side_is_fused_when_embedder_given():
    class Emb:  # toy embedder: counts two keywords
        def embed(self, texts):
            return [[t.lower().count("clock"), t.lower().count("orbit")] for t in texts]

    r = HybridRetriever(chunk_markdown(DOC, "workflow", "v"), embedder=Emb())
    assert r.search("clock")[0].chunk.section == "Clocks"


MANUAL = ROOT / "corpus" / "bernese54_terminal_session.txt"
REF_MANUAL = ROOT / "corpus" / "bernese52_manual.txt"
needs_manual = pytest.mark.skipif(not MANUAL.exists(),
                                  reason="run scripts/ingest_pdf.py ../../TERMINAL.pdf bernese54_terminal_session")
needs_ref_manual = pytest.mark.skipif(not REF_MANUAL.exists(),
                                      reason="run scripts/ingest_pdf.py ../../DOCU52.pdf bernese52_manual")


def tutorial_chunks():
    return [c for c in load_corpus(ROOT / "corpus", "5.4 tutorial") if c.document == "bernese54_terminal_session"]


def test_pdf_chunker_uses_numbered_headings_pages_and_skips_toc():
    toc = "\n".join(f"1.{k} Item . . . . {k}" for k in range(1, 8))
    body = "We use the program ORBGEN to prepare standard orbits from precise orbit files. " * 3
    text = (toc + "\n\f3 Chapter title\n\n3.2 Generate Orbit Files\n" + body
            + "\n\fMore text about ORBGEN and the ERP file used together with it, on the next page.")
    cs = chunk_pdf_text(text, "tut", "5.4")
    assert cs and all(c.section == "3.2 Generate Orbit Files" for c in cs)
    assert cs[0].page == 2 and "ORBGEN" in cs[0].programs
    assert not any("1.1 A" in c.text for c in cs)


def test_pdf_chunker_handles_reference_manual_style():
    # manual: "5.4.2." headings with a trailing dot, a coarser running header "5.4. ..." on each page, ligatures
    body = "The program ORBGEN reads the tabular orbit \ufb01les and writes standard orbits for the day. " * 3
    text = ("5.4. Preparation of Orbits\n\n5.4.2. Conversion to Tabular Format\n" + body
            + "\n\f5.4. Preparation of Orbits\n\n" + body)
    cs = chunk_pdf_text(text, "man", "5.2")
    assert cs and {c.section for c in cs} == {"5.4.2. Conversion to Tabular Format"}
    assert all("\ufb01" not in c.text for c in cs) and "tabular orbit files" in cs[0].text


def test_load_corpus_labels_each_document_with_its_own_version(tmp_path):
    (tmp_path / "a.md").write_text("# A\n\nsome text about clocks and orbits for the test\n", encoding="utf-8")
    (tmp_path / "bernese52_manual.txt").write_text(
        "5.4. Orbits\n" + "ORBGEN reads tabular orbit files and writes standard orbits. " * 3, encoding="utf-8")
    versions = {c.document: c.version for c in load_corpus(tmp_path, "5.4 tutorial")}
    assert versions == {"a": "5.4 tutorial", "bernese52_manual": "5.2 manual"}


@needs_manual
def test_manual_retrieval_finds_right_section_and_page():
    r = HybridRetriever(tutorial_chunks())
    top = r.search("What does ORBGEN need as input?")[0]
    assert top.chunk.section == "3.2 Generate Orbit Files" and top.coverage >= 0.6
    assert r.search("How do I convert bias SINEX with BIA2OSB")[0].chunk.section.startswith("3.4")


@needs_manual
def test_manual_does_not_cover_unrelated_questions():
    r = HybridRetriever(tutorial_chunks())
    for q in ("what is the capital of France", "how do I fix a truncated RINEX file"):
        hits = r.search(q)
        assert not hits or hits[0].coverage < 0.6, q


@needs_ref_manual
def test_reference_manual_is_cited_with_version_section_and_page():
    r = HybridRetriever(load_corpus(ROOT / "corpus", "5.4 tutorial"))
    top = r.search("How is the standard orbit generated with ORBGEN?", k=5)  # ranking is not tuned: top 5, not top 1
    hit = next(h for h in top if h.chunk.section.startswith("5.4.3."))
    assert hit.chunk.version == "5.2 manual" and hit.chunk.page in (147, 148)


@needs_ref_manual
def test_reference_manual_does_not_answer_unrelated_questions():
    r = HybridRetriever(load_corpus(ROOT / "corpus", "5.4 tutorial"))
    hits = r.search("what is the capital of France")
    assert not hits or hits[0].coverage < 0.6


# ---- explanation (FREQ_06) -------------------------------------------------
def retriever():
    return HybridRetriever(chunk_markdown(DOC, "workflow", "tutorial-5.4"))


def test_explanation_cites_only_used_passages():
    llm = FakeLLM(text="ORBGEN needs the internal EOP before it can run [1].")
    e = explain(llm, retriever(), task_id="t", about="V1",
                question="why does ORBGEN need EOP", )
    assert e.documentation_covers_question
    assert [c.section for c in e.citations] == ["Standard orbits"]
    assert e.citations[0].version == "tutorial-5.4" and e.citations[0].program_or_panel == "ORBGEN"


def test_no_relevant_passage_skips_llm_and_says_so():
    llm = FakeLLM(text="should never be used [1]")
    e = explain(llm, retriever(), task_id="t", about="V1", question="antenna calibration phase centre")
    assert not e.documentation_covers_question and not e.citations and llm.calls == []


def test_uncited_answer_is_downgraded():
    llm = FakeLLM(text="ORBGEN is great, trust me.")
    e = explain(llm, retriever(), task_id="t", about="V1", question="why does ORBGEN need EOP")
    assert not e.documentation_covers_question


def test_out_of_range_citation_is_ignored():
    llm = FakeLLM(text="Something [9].")
    e = explain(llm, retriever(), task_id="t", about="V1", question="why does ORBGEN need EOP")
    assert not e.documentation_covers_question



def test_only_names_the_document_introduces_as_programs_count():
    text = ("3.2 Generate Orbit Files\n" + "We use only one program, namely ORBGEN (\"Menu>Orbits\"), "
            "with the AIUB EQUATION and PRECISE FILES from GNSS products. " * 3)
    (c,) = chunk_pdf_text(text, "tut", "5.4")
    assert c.programs == ("ORBGEN",)
