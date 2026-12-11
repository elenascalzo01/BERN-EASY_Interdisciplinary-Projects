import re

# Words the user may type -> Elena's one-letter GNSS codes
GNSS_NAMES = {"gps": "G", "glonass": "R", "galileo": "E", "beidou": "C", "qzss": "J"}

# Capital words that are NOT station names
NOT_STATIONS = {"GNSS", "RINEX"}


def mock_extract(message: str) -> dict:
    """Very simple stand-in for Elena's extract_request (T2.2).

    Returns a dict with the SAME fields as her ProcessingRequestDraft,
    so it can be swapped for the real AI extraction later.
    Understands: station names in CAPITALS (MEDI or MEDI00ITA),
    dates as YYYY-MM-DD, GNSS names (GPS, Galileo...), sampling like "30 s",
    and the word "baseline" for the strategy.
    """
    found = re.findall(r"\b[A-Z]{4}(?:\d{2}[A-Z]{3})?\b", message)
    stations = [s for s in dict.fromkeys(found) if s not in NOT_STATIONS]
    dates = sorted(re.findall(r"\d{4}-\d{2}-\d{2}", message))
    systems = [code for name, code in GNSS_NAMES.items() if name in message.lower()]
    sampling = re.search(r"(\d+)\s*s\b", message)

    draft = {
        "stations": stations,
        "start_date": dates[0] if dates else None,
        "end_date": dates[-1] if dates else None,
        "gnss_systems": systems,
        "sampling_interval_s": float(sampling.group(1)) if sampling else None,
        "strategy": "baseline_daily" if "baseline" in message.lower() else None,
    }
    draft["follow_up_questions"] = follow_ups(draft)
    return draft


def follow_ups(draft: dict) -> list[str]:
    """One question for every field that is still missing."""
    questions = []
    if not draft["stations"]:
        questions.append("Which station(s) should be processed?")
    if not draft["start_date"]:
        questions.append("Which day or period (YYYY-MM-DD)?")
    if not draft["gnss_systems"]:
        questions.append("Which GNSS systems (e.g. GPS, Galileo)?")
    if not draft["sampling_interval_s"]:
        questions.append("Which sampling interval (e.g. 30 s)?")
    if not draft["strategy"]:
        questions.append("Which processing strategy do you want (e.g. daily baseline)?")
    return questions