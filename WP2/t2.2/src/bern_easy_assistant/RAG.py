"""Knowledge base for B3 (TREQ_02, FREQ_06).

PDR proposal "A + C": simple chunking plus hybrid search. Here chunks are
split by heading (section-aware, so citations name a section), every chunk keeps
its source document and version, and retrieval is BM25 (finds exact names such as
GPSEST, ORBGEN) optionally fused with vector search via reciprocal-rank fusion.

BM25 is pure Python so the core runs and is tested without extra packages. The
vector side takes any ``Embedder``; ``ChromaVectorIndex`` is the ChromaDB adapter.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Optional, Protocol, Sequence

_TOKEN = re.compile(r"[a-z0-9_]+")
_PROGRAM = re.compile(r"\b[A-Z][A-Z0-9]{3,8}[0-9]?\b")  # GPSEST, ORBGEN, BIA2OSB, SATCLK2
_STOP = frozenset("a an and are as at be by do does for from how i in is it of on or that the this to what when which why with you my need needs use used using can should would did get make".split())


def tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN.findall(text.lower()) if t not in _STOP]


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    text: str
    document: str  # TREQ_02: source document ...
    version: str  # ... and version stored with every chunk
    section: str
    programs: tuple[str, ...] = ()
    page: Optional[int] = None  # PDF page where the chunk starts


def chunk_markdown(text: str, document: str, version: str) -> list[Chunk]:
    """Split on markdown headings; long sections are split on blank lines (~1200 chars)."""
    chunks: list[Chunk] = []
    section, buf = document, []

    def flush() -> None:
        body = "\n".join(buf).strip()
        if not body:
            return
        parts, cur = [], ""
        for para in re.split(r"\n\s*\n", body):
            if cur and len(cur) + len(para) > 1200:
                parts.append(cur)
                cur = ""
            cur += ("\n\n" if cur else "") + para
        parts.append(cur)
        for part in parts:
            progs = tuple(sorted(set(_PROGRAM.findall(part))))
            chunks.append(Chunk(f"{document}#{len(chunks)}", f"{section}\n{part}", document,
                                version, section, progs))

    for line in text.splitlines():
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            flush()
            buf, section = [], m.group(2).strip()
        else:
            buf.append(line)
    flush()
    return chunks


# numbered section heading such as "3.2 Generate Orbit Files" (chapter lines "3 Terminal ..." are ignored)
_HEADING = re.compile(r"^\d+(\.\d+)+\s+[A-Z][a-z]")


def chunk_pdf_text(text: str, document: str, version: str, max_chars: int = 1200) -> list[Chunk]:
    """Chunk ``pdftotext`` output (pages separated by form feeds).

    Numbered headings ("3.2 Generate Orbit Files"), which also appear as running page
    headers in the Bernese tutorials, become the chunk's section. Table-of-contents pages are skipped. Chunks break on
    line boundaries and remember their starting page, so citations can name section + page.
    """
    chunks: list[Chunk] = []
    section = document
    buf: list[str] = []
    size = 0
    start_page = 1

    def flush() -> None:
        nonlocal size
        body = "\n".join(buf).strip()
        buf.clear()
        size = 0
        if len(body) < 80:  # running header alone / page numbers
            return
        progs = tuple(sorted(set(_PROGRAM.findall(body))))
        chunks.append(Chunk(f"{document}#{len(chunks)}", f"{section}\n{body}", document, version,
                            section, progs, start_page))

    for pno, page in enumerate(text.split("\f"), 1):
        lines = [ln.strip() for ln in page.splitlines()]
        if sum(". . ." in ln for ln in lines) > 5:  # table of contents / list of figures
            continue
        for ln in lines:
            if _HEADING.match(ln) and len(ln) < 90 and len(ln.split()) <= 12 and ". ." not in ln:
                if ln != section:
                    flush()
                    section = ln
                continue
            if size + len(ln) > max_chars:
                flush()
            if not buf:
                start_page = pno
            buf.append(ln)
            size += len(ln) + 1
    flush()
    return chunks



def load_corpus(directory: Path, version: str) -> list[Chunk]:
    out: list[Chunk] = []
    for p in sorted(Path(directory).glob("*.md")):
        out += chunk_markdown(p.read_text(encoding="utf-8"), p.stem, version)
    for p in sorted(Path(directory).glob("*.txt")):  # pdftotext output, see scripts/ingest_pdf.py
        out += chunk_pdf_text(p.read_text(encoding="utf-8"), p.stem, version)
    return out


class Embedder(Protocol):
    def embed(self, texts: Sequence[str]) -> list[list[float]]: ...


@dataclass
class Hit:
    chunk: Chunk
    score: float  # fused ranking score (relative, for ordering)
    coverage: float  # rarity-weighted share of query terms found in the chunk (0-1)


@dataclass
class HybridRetriever:
    chunks: list[Chunk]
    embedder: Optional[Embedder] = None
    k1: float = 1.5
    b: float = 0.75
    _tf: list[dict[str, int]] = field(init=False, repr=False)
    _df: dict[str, int] = field(init=False, repr=False)
    _avg: float = field(init=False, repr=False)
    _vec: list[list[float]] = field(init=False, repr=False, default_factory=list)

    def __post_init__(self) -> None:
        self._tf, self._df, lens = [], {}, []
        for c in self.chunks:
            toks = tokenize(c.text)
            tf: dict[str, int] = {}
            for t in toks:
                tf[t] = tf.get(t, 0) + 1
            self._tf.append(tf)
            lens.append(len(toks))
            for t in tf:
                self._df[t] = self._df.get(t, 0) + 1
        self._len = lens
        self._avg = (sum(lens) / len(lens)) if lens else 0.0
        if self.embedder and self.chunks:
            self._vec = self.embedder.embed([c.text for c in self.chunks])

    def _bm25(self, q_terms: list[str]) -> list[float]:
        n = len(self.chunks)
        scores = []
        for tf, ln in zip(self._tf, self._len):
            s = 0.0
            for t in q_terms:
                f = tf.get(t, 0)
                if not f:
                    continue
                idf = math.log(1 + (n - self._df[t] + 0.5) / (self._df[t] + 0.5))
                s += idf * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * ln / (self._avg or 1)))
            scores.append(s)
        return scores

    def _idf(self, term: str) -> float:
        n, df = len(self.chunks), self._df.get(term, 0)
        return math.log(1 + (n - df + 0.5) / (df + 0.5))

    def _coverage(self, q_terms: list[str], i: int) -> float:
        """Share of the query's rarity-weighted terms found in chunk i (rare names count more)."""
        total = sum(self._idf(t) for t in q_terms)
        return sum(self._idf(t) for t in q_terms if t in self._tf[i]) / total if total else 0.0

    @staticmethod
    def _cos(a: list[float], b: list[float]) -> float:
        na = math.sqrt(sum(x * x for x in a)) or 1.0
        nb = math.sqrt(sum(x * x for x in b)) or 1.0
        return sum(x * y for x, y in zip(a, b)) / (na * nb)

    def search(self, query: str, k: int = 4, program: Optional[str] = None) -> list[Hit]:
        """Top-k chunks. ``program`` filters on a program/panel name found in the chunk."""
        q_terms = sorted(set(tokenize(query)))
        if not q_terms or not self.chunks:
            return []
        if program is None:  # a program name written in capitals narrows the search (PDR: filter)
            known = {p for c in self.chunks for p in c.programs}
            named = [t for t in _PROGRAM.findall(query) if t in known]
            program = named[0] if named else None
        allowed = [i for i, c in enumerate(self.chunks)
                   if not program or program.upper() in c.programs]
        bm = self._bm25(q_terms)
        rank_bm = sorted((i for i in allowed if bm[i] > 0), key=lambda i: -bm[i])
        fused: dict[int, float] = {i: 1 / (60 + r) for r, i in enumerate(rank_bm)}
        if self._vec and self.embedder:
            qv = self.embedder.embed([query])[0]
            sims = {i: self._cos(qv, self._vec[i]) for i in allowed}
            for r, i in enumerate(sorted(sims, key=lambda i: -sims[i])[: max(k * 3, 10)]):
                fused[i] = fused.get(i, 0.0) + 1 / (60 + r)
        hits = []
        for i in sorted(fused, key=lambda i: -fused[i])[:k]:
            cov = self._coverage(q_terms, i)
            hits.append(Hit(self.chunks[i], fused[i], cov))
        return hits


class ChromaVectorIndex:  # pragma: no cover - needs `pip install chromadb`; untested
    """Persists chunks with source/version metadata in ChromaDB (TREQ_02).

    Not yet connected to ``HybridRetriever``: the embedding model and the Chroma
    container are decided in T5.2. Until then the vector side is an ``Embedder``.
    """

    def __init__(self, path: str, name: str = "bernese_docs") -> None:
        import chromadb

        self.col = chromadb.PersistentClient(path=path).get_or_create_collection(name)

    def add(self, chunks: Iterable[Chunk]) -> None:
        cs = list(chunks)
        self.col.upsert(
            ids=[c.chunk_id for c in cs], documents=[c.text for c in cs],
            metadatas=[{"document": c.document, "version": c.version, "section": c.section,
                        "programs": ",".join(c.programs)} for c in cs],
        )

    def query(self, text: str, k: int = 4) -> list[str]:
        return self.col.query(query_texts=[text], n_results=k)["ids"][0]
