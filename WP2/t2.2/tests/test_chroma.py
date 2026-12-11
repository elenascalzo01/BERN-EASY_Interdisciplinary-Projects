import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).parent))

from test_assistant import DOC, FakeLLM  # noqa: E402

from bern_easy_assistant import HybridRetriever, chunk_markdown, chunk_pdf_text, explain  # noqa: E402

# ---- ChromaDB vector side (TREQ_02): skipped as a whole when chromadb is not installed
chromadb = pytest.importorskip("chromadb")
from bern_easy_assistant import ChromaVectorIndex, build_retriever  # noqa: E402
from bern_easy_assistant.explainer import is_relevant  # noqa: E402


class ToyEF:
    """Deterministic embedding function (keyword counts): no model download, offline tests."""

    def __init__(self):
        pass

    @staticmethod
    def name():
        return "toy"

    def __call__(self, input):
        words = ("clock", "orbit", "bias", "weather")
        return [[float(t.lower().count(w)) + 0.01 for w in words] for t in input]

    def embed_query(self, input):
        return self(input)

    def embed_documents(self, input):
        return self(input)


def test_chroma_sync_is_idempotent_and_removes_stale_chunks(tmp_path):
    chunks = chunk_markdown(DOC, "workflow", "tutorial-5.4")
    ix = ChromaVectorIndex(tmp_path, embedding_function=ToyEF())
    assert ix.sync(chunks) == (len(chunks), 0)
    assert ix.sync(chunks) == (0, 0)  # nothing re-embedded
    assert ix.sync(chunks[:1]) == (0, len(chunks) - 1)  # corpus shrank
    edited = [type(chunks[0])(**{**chunks[0].__dict__, "text": chunks[0].text + " changed"})]
    assert ix.sync(edited) == (1, 1)  # changed text -> replaced


def test_chroma_stores_source_version_section_and_page(tmp_path):
    chunks = chunk_pdf_text("3.2 Generate Orbit Files\n" + "The program ORBGEN makes standard orbits. " * 5, "tut", "5.4")
    ix = ChromaVectorIndex(tmp_path, embedding_function=ToyEF())
    ix.sync(chunks)
    meta = ix.col.get(include=["metadatas"])["metadatas"][0]
    assert (meta["document"], meta["version"], meta["section"]) == ("tut", "5.4", "3.2 Generate Orbit Files")
    assert meta["page"] == 1 and "ORBGEN" in meta["programs"]


def test_hybrid_with_chroma_ranks_by_meaning_and_persists(tmp_path):
    chunks = chunk_markdown(DOC, "workflow", "v")
    r = HybridRetriever(chunks, vectors=ChromaVectorIndex(tmp_path, embedding_function=ToyEF()))
    r.vectors.sync(chunks)
    hit = r.search("timing of the satellites clock")[0]
    assert hit.chunk.section == "Clocks" and hit.similarity is not None
    again = ChromaVectorIndex(tmp_path, embedding_function=ToyEF())  # new process, same folder
    assert again.sync(chunks) == (0, 0)


def test_build_retriever_without_chroma_is_keyword_only():
    assert build_retriever(ROOT / "corpus", "x").vectors is None


def test_vector_similarity_alone_can_open_the_gate_but_model_can_still_refuse():
    from bern_easy_assistant.RAG import Chunk, Hit
    c = Chunk("c", "x", "d", "v", "s")
    assert is_relevant([Hit(c, 0.1, coverage=0.2, similarity=0.5)])
    assert not is_relevant([Hit(c, 0.1, coverage=0.2, similarity=0.2)])
    assert not is_relevant([])

    class R:  # retriever stub that always passes the gate
        def search(self, *a, **k):
            return [Hit(c, 0.1, coverage=0.1, similarity=0.9)]

    e = explain(FakeLLM(text="NOT_COVERED"), R(), task_id="t", about="V", question="q")
    assert not e.documentation_covers_question and not e.citations
