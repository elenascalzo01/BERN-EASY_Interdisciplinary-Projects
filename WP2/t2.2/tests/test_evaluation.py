"""The evaluation harness itself: gold files are well-formed, scoring is right (no network, no API key)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bern_easy_assistant import HybridRetriever, chunk_markdown, load_corpus  # noqa: E402
from bern_easy_assistant.evaluation import (  # noqa: E402
    evaluate_extraction, evaluate_retrieval, load_gold, matches, section_number)

RET = load_gold(ROOT / "eval" / "retrieval_gold.json")
EXT = load_gold(ROOT / "eval" / "extraction_gold.json")
TUT, MAN = ROOT / "corpus" / "bernese54_terminal_session.txt", ROOT / "corpus" / "bernese52_manual.txt"


def test_section_number_and_matching():
    assert section_number("5.4.3. Generation of Standard Orbit Information") == "5.4.3"
    assert section_number("3.2 Generate Orbit Files") == "3.2"

    class C:  # minimal chunk
        document, section = "d", "6.4.2. Strategies"

    assert matches(C, [{"document": "d", "section": "6.4"}])
    assert matches(C, [{"document": "d", "section": "6.4.2"}])
    assert not matches(C, [{"document": "d", "section": "6.4.20"}, {"document": "other", "section": "6.4"}])


@pytest.mark.skipif(not (TUT.exists() and MAN.exists()), reason="corpus not generated")
def test_every_accepted_section_exists_in_the_corpus():
    sections = {(c.document, section_number(c.section)) for c in load_corpus(ROOT / "corpus", "x")}
    for q in RET["answerable"]:
        found = [a for a in q["accept"]
                 if any(d == a["document"] and (n == a["section"] or n.startswith(a["section"] + "."))
                        for d, n in sections)]
        assert found, f"no accepted section exists for: {q['question']}"


def test_retrieval_scoring_on_a_tiny_corpus():
    doc = "# Orbits\n\nORBGEN builds standard orbits from precise orbit files.\n\n# Clocks\n\nCLKEST estimates satellite clocks.\n"
    r = HybridRetriever(chunk_markdown(doc, "d", "v"))
    gold = {"answerable": [{"question": "how does ORBGEN build standard orbits",
                            "accept": [{"document": "d", "section": "Orbits"}]}],
            "unanswerable": ["what is the capital of France"]}
    # markdown sections have no numbers, so matches() cannot accept them: the report must say "missed"
    rep = evaluate_retrieval(r, gold)
    assert rep.hit_at[1] == 0 and len(rep.misses) == 1 and rep.wrongly_answered == []


def test_extraction_gold_is_well_formed():
    ids = [c["id"] for c in EXT["cases"]]
    assert len(ids) == len(set(ids)) >= 20
    for c in EXT["cases"]:
        assert c["message"] and ("expected" in c)


class Oracle:
    """Answers each message with its gold values: checks the scoring, not a model."""

    def __init__(self, cases):
        self.by_msg = {c["message"]: c for c in cases}

    def tool_call(self, *, user, **kw):
        msg = user.split("<<<\n", 1)[1].rsplit("\n>>>", 1)[0]
        c = self.by_msg[msg]
        if c.get("expect_error"):
            return {"stations": ["MEDI"], "start_date": "2026-02-28", "end_date": "2026-02-26"}
        exp = {k: v for k, v in c["expected"].items() if v is not None}
        if c.get("previous"):  # the extractor merges, so returning only the change is enough
            exp = {k: v for k, v in exp.items() if c["previous"].get(k) != v} or exp
        return exp

    def text(self, **kw):
        raise AssertionError("not used")


class Wrong(Oracle):
    """Fills every gold-empty field with an invented value."""

    def tool_call(self, **kw):
        out = super().tool_call(**kw)
        out.setdefault("sampling_interval_s", 1)
        out.setdefault("strategy", "invented")
        return out


def test_oracle_scores_perfectly():
    rep = evaluate_extraction(Oracle(EXT["cases"]), EXT)
    assert rep.exact_draft == 1 and rep.field_accuracy == 1 and rep.false_fill_rate == 0
    assert rep.errors_right == 1 and rep.missing_fields_right == 1, rep.failures


def test_invented_values_are_counted():
    rep = evaluate_extraction(Wrong(EXT["cases"]), EXT)
    assert rep.false_fill_rate > 0 and rep.exact_draft < 1
    assert any("strategy" in f.get("wrong", {}) for f in rep.failures)
