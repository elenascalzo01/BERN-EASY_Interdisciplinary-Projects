"""Knowledge base for B3 (TREQ_02, FREQ_06).

PDR proposal "A + C": simple chunking plus hybrid search. Here chunks are
split by heading (section-aware, so citations name a section), every chunk keeps
its source document and version, and retrieval is BM25 (finds exact names such as
GPSEST, ORBGEN) optionally fused with vector search via reciprocal-rank fusion.

BM25 is pure Python so the core runs and is tested without extra packages. The
vector side takes any ``Embedder``; ``ChromaVectorIndex`` is the ChromaDB adapter.
"""
from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Optional, Protocol, Sequence

_TOKEN = re.compile(r"[a-z0-9_]+")
_PROGRAM = re.compile(r"\b[A-Z][A-Z0-9]{3,8}[0-9]?\b")  # GPSEST, ORBGEN, BIA2OSB, SATCLK2
# capitalised words in the tutorial that look like program names but are not
_NOT_PROGRAMS = frozenset("AIUB CODE CONFIG EQUATION GLONASS GALILEO BEIDOU RINEX SINEX IGS20 ITRF2020 EXAMPLE INTRO DATAPOOL SAVEDISK MENU NOTE".split())
_STOP = frozenset("a an and are as at be by do does for from how i in is it of on or that the this to what when which why with you my need needs use used using can should would did get make".split())


_INTRODUCED = (re.compile(r"(?:[Pp]rograms?|namely)\s+([A-Z][A-Z0-9]{3,8}[0-9]?)\b"),
               re.compile(r"\b([A-Z][A-Z0-9]{3,8}[0-9]?)\s*\(\"Menu>"))


def known_programs(text: str) -> frozenset[str]:
    """Names a document itself introduces as programs: "program GPSEST", 'ORBGEN ("Menu>...")'."""
    return frozenset(n for rx in _INTRODUCED for n in rx.findall(text))


def find_programs(text: str, known: Optional[frozenset[str]] = None) -> tuple[str, ...]:
    """Program names in ``text``, most frequent first (so the first is the one discussed).
    With ``known`` only those names count; otherwise a capital-letters heuristic is used."""
    counts: dict[str, int] = {}
    for name in _PROGRAM.findall(text):
        if (name in known) if known is not None else (name not in _NOT_PROGRAMS):
            counts[name] = counts.get(name, 0) + 1
    return tuple(sorted(counts, key=lambda n: (-counts[n], n)))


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
            progs = find_programs(part)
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
# (the 5.2 reference manual writes "5.4.2. Title" with a trailing dot)
_HEADING = re.compile(r"^\d+(\.\d+)+\.?\s+[A-Z][a-z]")
_NUMBER = re.compile(r"^(\d+(?:\.\d+)*)")
_LIGATURES = str.maketrans({0xFB00: "ff", 0xFB01: "fi", 0xFB02: "fl", 0xFB03: "ffi", 0xFB04: "ffl"})


def _is_running_header(line: str, section: str) -> bool:
    """A page-top heading that is only an ancestor of the current section (the manual repeats
    "5.4. Preparation..." on every page of 5.4.x), so it must not reset the section."""
    a, b = _NUMBER.match(line), _NUMBER.match(section)
    if not (a and b):
        return False
    pa, pb = a.group(1).split("."), b.group(1).split(".")
    return len(pa) < len(pb) and pb[: len(pa)] == pa


def chunk_pdf_text(text: str, document: str, version: str, max_chars: int = 1200) -> list[Chunk]:
    """Chunk ``pdftotext`` output (pages separated by form feeds).

    Numbered headings ("3.2 Generate Orbit Files"), which also appear as running page
    headers in the Bernese tutorials, become the chunk's section. Table-of-contents pages are skipped. Chunks break on
    line boundaries and remember their starting page, so citations can name section + page.
    """
    text = text.translate(_LIGATURES)  # PDF ligatures (ﬁ, ﬂ) would break keyword search
    chunks: list[Chunk] = []
    known = known_programs(text)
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
        progs = find_programs(body, known)
        chunks.append(Chunk(f"{document}#{len(chunks)}", f"{section}\n{body}", document, version,
                            section, progs, start_page))

    for pno, page in enumerate(text.split("\f"), 1):
        lines = [ln.strip() for ln in page.splitlines()]
        if sum(". . ." in ln for ln in lines) > 5:  # table of contents / list of figures
            continue
        first = next((ln for ln in lines if ln), "")
        for ln in lines:
            if _HEADING.match(ln) and len(ln) < 90 and len(ln.split()) <= 12 and ". ." not in ln:
                if ln == first and _is_running_header(ln, section):
                    continue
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



# Documents that belong to a different Bernese version than the default passed to load_corpus,
# so every chunk (and citation) names the version of the document it came from.
DOCUMENT_VERSIONS = {"bernese52_manual": "5.2 manual"}


def load_corpus(directory: Path, version: str, versions: dict[str, str] | None = None) -> list[Chunk]:
    versions = {**DOCUMENT_VERSIONS, **(versions or {})}
    out: list[Chunk] = []
    for p in sorted(Path(directory).glob("*.md")):
        out += chunk_markdown(p.read_text(encoding="utf-8"), p.stem, versions.get(p.stem, version))
    for p in sorted(Path(directory).glob("*.txt")):  # pdftotext output, see scripts/ingest_pdf.py
        out += chunk_pdf_text(p.read_text(encoding="utf-8"), p.stem, versions.get(p.stem, version))
    return out


class Embedder(Protocol):
    def embed(self, texts: Sequence[str]) -> list[list[float]]: ...


class VectorIndex(Protocol):
    """Semantic side of the hybrid search: ranks chunks for a query."""

    def rank(self, query: str, k: int) -> list[tuple[str, float]]:
        """Best ``k`` (chunk_id, cosine similarity), most similar first."""


class EmbedderVectorIndex:
    """In-memory vector index over any ``Embedder``. Used in tests and small setups."""

    def __init__(self, chunks: Sequence[Chunk], embedder: Embedder) -> None:
        self.embedder = embedder
        self.ids = [c.chunk_id for c in chunks]
        self.vecs = embedder.embed([c.text for c in chunks]) if chunks else []

    @staticmethod
    def _cos(a: list[float], b: list[float]) -> float:
        na = math.sqrt(sum(x * x for x in a)) or 1.0
        nb = math.sqrt(sum(x * x for x in b)) or 1.0
        return sum(x * y for x, y in zip(a, b)) / (na * nb)

    def rank(self, query: str, k: int) -> list[tuple[str, float]]:
        if not self.vecs:
            return []
        qv = self.embedder.embed([query])[0]
        scored = sorted(((i, self._cos(qv, v)) for i, v in zip(self.ids, self.vecs)),
                        key=lambda x: -x[1])
        return scored[:k]


class ChromaVectorIndex:
    """ChromaDB vector index (TREQ_02): persistent, every chunk stored with its
    source document, version, section, programs and page.

    Embeddings come from Chroma's default local model (all-MiniLM-L6-v2 via ONNX,
    ~80 MB downloaded once to ``~/.chroma``; no API key). Pass ``embedding_function``
    to use another model. ``sync`` is idempotent: unchanged chunks are not re-embedded,
    changed or removed ones are updated or deleted (the stored ID includes a text hash).
    """

    def __init__(self, path: str | Path, name: str = "bernese_docs", embedding_function=None) -> None:
        import chromadb

        kw = {"embedding_function": embedding_function} if embedding_function else {}
        self.col = chromadb.PersistentClient(path=str(path)).get_or_create_collection(
            name, metadata={"hnsw:space": "cosine"}, **kw)

    @staticmethod
    def _key(c: Chunk) -> str:
        return f"{c.chunk_id}:{hashlib.sha1(c.text.encode('utf-8')).hexdigest()[:10]}"

    def sync(self, chunks: Sequence[Chunk]) -> tuple[int, int]:
        """Make the collection match ``chunks``. Returns (added, removed)."""
        want = {self._key(c): c for c in chunks}
        have = set(self.col.get(include=[])["ids"])
        stale = sorted(have - want.keys())
        if stale:
            self.col.delete(ids=stale)
        new = [want[k] for k in want if k not in have]
        for i in range(0, len(new), 100):  # batches keep memory and request size small
            part = new[i:i + 100]
            self.col.add(
                ids=[self._key(c) for c in part], documents=[c.text for c in part],
                metadatas=[{"chunk_id": c.chunk_id, "document": c.document, "version": c.version,
                            "section": c.section, "programs": ",".join(c.programs),
                            "page": c.page or 0} for c in part])
        return len(new), len(stale)

    def rank(self, query: str, k: int) -> list[tuple[str, float]]:
        n = min(k, self.col.count())
        if n == 0:
            return []
        r = self.col.query(query_texts=[query], n_results=n, include=["metadatas", "distances"])
        return [(m["chunk_id"], 1.0 - d) for m, d in zip(r["metadatas"][0], r["distances"][0])]


@dataclass
class Hit:
    chunk: Chunk
    score: float  # fused ranking score (relative, for ordering)
    coverage: float  # rarity-weighted share of query terms found in the chunk (0-1)
    similarity: Optional[float] = None  # cosine similarity from the vector index, if used


@dataclass
class HybridRetriever:
    """BM25 + (optional) vector search fused by reciprocal rank (PDR: hybrid search).

    ``vectors`` is any ``VectorIndex`` (``ChromaVectorIndex`` in production). For
    convenience, ``embedder`` builds an in-memory index instead.
    """

    chunks: list[Chunk]
    vectors: Optional[VectorIndex] = None
    embedder: Optional[Embedder] = None
    k1: float = 1.5
    b: float = 0.75
    _tf: list[dict[str, int]] = field(init=False, repr=False)
    _df: dict[str, int] = field(init=False, repr=False)
    _avg: float = field(init=False, repr=False)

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
        self._pos = {c.chunk_id: i for i, c in enumerate(self.chunks)}
        if self.vectors is None and self.embedder and self.chunks:
            self.vectors = EmbedderVectorIndex(self.chunks, self.embedder)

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

    def search(self, query: str, k: int = 4, program: Optional[str] = None) -> list[Hit]:
        """Top-k chunks. ``program`` filters on a program/panel name found in the chunk."""
        q_terms = sorted(set(tokenize(query)))
        if not q_terms or not self.chunks:
            return []
        if program is None:  # a program name written in capitals narrows the search (PDR: filter)
            known = {p for c in self.chunks for p in c.programs}
            named = [t for t in _PROGRAM.findall(query) if t in known]
            program = named[0] if named else None
        allowed = {i for i, c in enumerate(self.chunks)
                   if not program or program.upper() in c.programs}
        bm = self._bm25(q_terms)
        rank_bm = sorted((i for i in allowed if bm[i] > 0), key=lambda i: -bm[i])
        fused: dict[int, float] = {i: 1 / (60 + r) for r, i in enumerate(rank_bm)}
        sims: dict[int, float] = {}
        if self.vectors:
            ranked = [(self._pos[cid], s) for cid, s in
                      self.vectors.rank(query, min(len(self.chunks), 60)) if cid in self._pos]
            r = 0
            for i, s in ranked:
                if i in allowed:
                    sims[i] = s
                    fused[i] = fused.get(i, 0.0) + 1 / (60 + r)
                    r += 1
        hits = []
        for i in sorted(fused, key=lambda i: -fused[i])[:k]:
            hits.append(Hit(self.chunks[i], fused[i], self._coverage(q_terms, i), sims.get(i)))
        return hits


def build_retriever(corpus_dir: str | Path, version: str, chroma_path: str | Path | None = None,
                    embedding_function=None) -> HybridRetriever:
    """Load the corpus and return a retriever. With ``chroma_path`` the vector side is a
    persistent ChromaDB collection (synced to the corpus); without it, keyword search only."""
    chunks = load_corpus(Path(corpus_dir), version)
    if chroma_path is None:
        return HybridRetriever(chunks)
    index = ChromaVectorIndex(chroma_path, embedding_function=embedding_function)
    index.sync(chunks)
    return HybridRetriever(chunks, vectors=index)
