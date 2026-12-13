"""Extraction accuracy on eval/extraction_gold.json with the REAL Claude API (needs ANTHROPIC_API_KEY,
costs a few cents). Run from WP2/t2.2:
    python eval/run_extraction.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from bern_easy_assistant import AnthropicClient  # noqa: E402
from bern_easy_assistant.evaluation import evaluate_extraction, load_gold  # noqa: E402

client = AnthropicClient()
rep = evaluate_extraction(client, load_gold(ROOT / "eval" / "extraction_gold.json")).as_dict()
rep["model"] = client.models["extract"]
(ROOT / "eval" / "results" / "extraction.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(rep, indent=1, ensure_ascii=False))
