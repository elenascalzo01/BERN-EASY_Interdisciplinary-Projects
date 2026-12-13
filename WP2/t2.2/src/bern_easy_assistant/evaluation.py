"""Measure B3: does retrieval find the right section, does extraction read the right fields.

Gold files live in ``eval/``. Nothing here calls the network by itself: the extraction run takes
any ``LLMClient`` (the real ``AnthropicClient`` or a test double).
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "t2.1" / "src"))
from bern_easy_schema import ProcessingRequestDraft  # noqa: E402

from .extractor import extract_request  # noqa: E402
from .RAG import HybridRetriever  # noqa: E402

GATE = 0.6  # keyword-coverage gate used by the explainer (MIN_COVERAGE)


def section_number(section: str) -> str:
    """'5.4.3. Generation of ...' -> '5.4.3'."""
    m = re.match(r"^(\d+(?:\.\d+)*)", section)
    return m.group(1) if m else ""


def matches(chunk, accepted: list[dict]) -> bool:
    """A chunk is right if it lies in one of the accepted sections (the section itself or a subsection)."""
    num = section_number(chunk.section)
    for a in accepted:
        if chunk.document != a["document"]:
            continue
        p = a["section"]
        if num == p or num.startswith(p + "."):
            return True
    return False


# ---------------------------------------------------------------------------
# retrieval
# ---------------------------------------------------------------------------
@dataclass
class RetrievalReport:
    n_answerable: int
    hit_at: dict[int, float]
    mrr: float
    n_unanswerable: int
    wrongly_answered: list[str]  # unanswerable questions whose top hit passes the gate
    misses: list[dict] = field(default_factory=list)  # answerable questions not found in the top 5
    gate_blocked_answerable: list[str] = field(default_factory=list)  # right section found, but gate would close

    def as_dict(self) -> dict[str, Any]:
        return {
            "n_answerable": self.n_answerable,
            "hit_at": {str(k): round(v, 3) for k, v in self.hit_at.items()},
            "mrr": round(self.mrr, 3),
            "n_unanswerable": self.n_unanswerable,
            "unanswerable_wrongly_passing_gate": self.wrongly_answered,
            "answerable_blocked_by_gate": self.gate_blocked_answerable,
            "misses": self.misses,
        }


def evaluate_retrieval(retriever: HybridRetriever, gold: dict, ks=(1, 3, 5)) -> RetrievalReport:
    ranks: list[Optional[int]] = []
    misses, blocked = [], []
    for q in gold["answerable"]:
        hits = retriever.search(q["question"], k=max(ks))
        rank = next((i for i, h in enumerate(hits, 1) if matches(h.chunk, q["accept"])), None)
        ranks.append(rank)
        if rank is None:
            misses.append({"question": q["question"], "top": [f"{h.chunk.document[:8]} {h.chunk.section[:50]}" for h in hits[:3]]})
        elif hits[rank - 1].coverage < GATE and not (hits[0].similarity or 0) >= 0.40:
            blocked.append(q["question"])
    n = len(ranks)
    wrong = []
    for q in gold["unanswerable"]:
        hits = retriever.search(q, k=1)
        if hits and (hits[0].coverage >= GATE or (hits[0].similarity or 0) >= 0.40):
            wrong.append(q)
    return RetrievalReport(
        n_answerable=n,
        hit_at={k: sum(1 for r in ranks if r and r <= k) / n for k in ks},
        mrr=sum(1 / r for r in ranks if r) / n,
        n_unanswerable=len(gold["unanswerable"]),
        wrongly_answered=wrong, misses=misses, gate_blocked_answerable=blocked,
    )


# ---------------------------------------------------------------------------
# extraction
# ---------------------------------------------------------------------------
FIELDS = ("stations", "start_date", "end_date", "gnss_systems", "sampling_interval_s", "strategy")


def _norm(name: str, value: Any) -> Any:
    if value in (None, [], ""):
        return None
    if name in ("stations", "gnss_systems"):
        return sorted(str(getattr(v, "value", v)) for v in value)
    if name in ("start_date", "end_date"):
        return value.isoformat() if isinstance(value, date) else str(value)
    if name == "sampling_interval_s":
        return float(value)
    return value


@dataclass
class ExtractionReport:
    n_cases: int
    field_accuracy: float  # over all fields of all cases that expected a result
    exact_draft: float  # share of cases where all six fields are right
    false_fill_rate: float  # fields filled although the gold value is empty (invented values)
    missing_fields_right: float  # computed missing_fields equals the gold's
    errors_right: float  # cases that must end in a typed error (and cases that must not)
    per_field: dict[str, float]
    failures: list[dict] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        r = lambda x: round(x, 3)  # noqa: E731
        return {
            "n_cases": self.n_cases, "field_accuracy": r(self.field_accuracy), "exact_draft": r(self.exact_draft),
            "false_fill_rate": r(self.false_fill_rate), "missing_fields_right": r(self.missing_fields_right),
            "errors_right": r(self.errors_right), "per_field": {k: r(v) for k, v in self.per_field.items()},
            "failures": self.failures,
        }


def evaluate_extraction(client, gold: dict) -> ExtractionReport:
    ok = {f: 0 for f in FIELDS}
    total = 0
    exact = miss_ok = err_ok = false_fills = empty_golds = 0
    failures = []
    cases = gold["cases"]
    for c in cases:
        prev = ProcessingRequestDraft.model_validate(c["previous"]) if c.get("previous") else None
        res = extract_request(client, c["message"], prev)
        want_error = bool(c.get("expect_error"))
        err_ok += (res.error is not None) == want_error
        if want_error:
            if res.error is None:
                failures.append({"id": c["id"], "problem": "expected a typed error, got a draft"})
            exact += res.error is not None
            miss_ok += res.error is not None
            continue
        expected = {f: c["expected"].get(f) for f in FIELDS}
        wrong = {}
        for f in FIELDS:
            got, want = _norm(f, getattr(res.draft, f)), _norm(f, expected[f])
            total += 1
            if got == want:
                ok[f] += 1
            else:
                wrong[f] = {"expected": want, "got": got}
            if want is None:
                empty_golds += 1
                false_fills += got is not None
        exact += not wrong
        want_missing = [f for f in FIELDS if _norm(f, expected[f]) is None]
        miss_ok += sorted(res.missing_fields) == sorted(want_missing)
        if wrong:
            failures.append({"id": c["id"], "message": c["message"], "wrong": wrong})
    n = len(cases)
    n_scored = sum(1 for c in cases if not c.get("expect_error"))
    return ExtractionReport(
        n_cases=n,
        field_accuracy=sum(ok.values()) / total if total else 0.0,
        exact_draft=exact / n,
        false_fill_rate=false_fills / empty_golds if empty_golds else 0.0,
        missing_fields_right=miss_ok / n,
        errors_right=err_ok / n,
        per_field={f: ok[f] / n_scored for f in FIELDS} if n_scored else {},
        failures=failures,
    )


def load_gold(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))
