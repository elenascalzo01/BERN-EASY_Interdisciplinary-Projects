import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bern_easy_assistant import (  # noqa: E402
    HybridRetriever, LLMUnavailable, chunk_markdown, explain, extract_request, load_corpus,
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


def test_real_corpus_loads_and_answers_a_known_question():
    chunks = load_corpus(ROOT / "corpus", "T4.1 tutorial-derived")
    assert len(chunks) > 5
    hits = HybridRetriever(chunks).search("ORBGEN standard orbits")
    assert hits and "ORBGEN" in hits[0].chunk.text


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
