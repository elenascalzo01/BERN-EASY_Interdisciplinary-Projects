import hashlib
import re
from datetime import date, timedelta


def guess_file_type(name: str) -> str:
    """Guess Elena's FileType from the file name (simple mock rules)."""
    n = name.upper()
    if "_MO." in n or n.endswith((".CRX.GZ", ".CRX", ".RNX")):
        return "rinex_observation"
    if "_ORB." in n or ".SP3" in n:
        return "precise_orbit"
    if "_CLK." in n:
        return "satellite_clock"
    if "_ERP." in n:
        return "erp"
    if "_OSB." in n or ".BIA" in n:
        return "bias"
    return "other"


def guess_compression(name: str) -> str:
    n = name.lower()
    if n.endswith(".crx.gz"):
        return "hatanaka_gzip"
    if n.endswith(".gz"):
        return "gzip"
    if n.endswith(".z"):
        return "unix_compress"
    return "none"


def guess_day(name: str) -> str | None:
    """Long file names contain year + day of year, e.g. _20260570000_ -> 2026-02-26."""
    m = re.search(r"_(\d{4})(\d{3})\d{4}_", name)
    if not m:
        return None
    year, doy = int(m.group(1)), int(m.group(2))
    return (date(year, 1, 1) + timedelta(days=doy - 1)).isoformat()


def describe_file(file_id: str, name: str, content: bytes) -> dict:
    """One inventory entry with the SAME fields as Elena's FileInventory files."""
    file_type = guess_file_type(name)
    station = None
    if file_type == "rinex_observation" and re.match(r"^[A-Z0-9]{4}\d{2}[A-Z]{3}", name):
        station = name[:9]
    return {
        "file_id": file_id,
        "file_type": file_type,
        "original_name": name,
        "relative_path": f"uploads/{name}",
        "runtime_path": None,
        "station": station,
        "day": guess_day(name),
        "compression": guess_compression(name),
        "source_kind": "user_upload",
        "source_reference": None,
        "acquisition_status": "received",
        "check_status": "not_checked",
        "checksum": {"algorithm": "sha256", "value": hashlib.sha256(content).hexdigest()},
        "notes": "",
    }