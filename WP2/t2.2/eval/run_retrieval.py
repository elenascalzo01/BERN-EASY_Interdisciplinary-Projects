"""Retrieval quality on eval/retrieval_gold.json. Run from WP2/t2.2:
    python eval/run_retrieval.py            # keyword search only (offline)
    python eval/run_retrieval.py --chroma   # hybrid with ChromaDB (first run downloads ~80 MB model)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from bern_easy_assistant import build_retriever  # noqa: E402
from bern_easy_assistant.evaluation import evaluate_retrieval, load_gold  # noqa: E402

chroma = "--chroma" in sys.argv
kb = build_retriever(ROOT / "corpus", "5.4 tutorial", chroma_path=ROOT / "chroma_db" if chroma else None)
rep = evaluate_retrieval(kb, load_gold(ROOT / "eval" / "retrieval_gold.json")).as_dict()
rep["mode"] = "hybrid (BM25 + Chroma)" if chroma else "keyword only (BM25)"
out = ROOT / "eval" / "results" / ("retrieval_hybrid.json" if chroma else "retrieval_keyword.json")
out.write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(rep, indent=1, ensure_ascii=False))
