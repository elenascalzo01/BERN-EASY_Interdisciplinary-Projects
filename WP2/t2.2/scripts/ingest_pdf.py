"""Convert a Bernese PDF to the text corpus used by the knowledge base.

Needs `pdftotext` (poppler). Run from WP2/t2.2:
    python scripts/ingest_pdf.py ../../TERMINAL.pdf bernese54_terminal_session
The output goes to corpus/<name>.txt (git-ignored: regenerate from the PDF).
"""
import subprocess
import sys
from pathlib import Path

src, name = Path(sys.argv[1]), sys.argv[2]
out = Path(__file__).resolve().parents[1] / "corpus" / f"{name}.txt"
subprocess.run(["pdftotext", "-enc", "UTF-8", "-layout", str(src), str(out)], check=True)
print(f"wrote {out} ({out.stat().st_size // 1024} KiB)")
