"""Generate the JSON Schema files in ../schemas from the Pydantic models.

Run from WP2/t2.1:  python scripts/export_schemas.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bern_easy_schema import models as m  # noqa: E402

# One schema per data object on the B1..B7 interfaces (PDR "Data flow" slide).
OBJECTS = {
    "TaskRequest": m.TaskRequest,  # B1 -> B2
    "ProcessingRequestDraft": m.ProcessingRequestDraft,  # B3 tool-call output
    "ProcessingRequest": m.ProcessingRequest,  # B2 -> B4 (confirmed)
    "FileInventory": m.FileInventory,  # B4 -> B2
    "ValidationReport": m.ValidationReport,  # B5 -> B2
    "HandoffToB6": m.HandoffToB6,  # B2 -> B6
    "CampaignPackage": m.CampaignPackage,  # B6 -> B2
    "JobStatus": m.JobStatus,  # B7 -> B2
    "Explanation": m.Explanation,  # B3 -> B2
    "ModuleError": m.ModuleError,  # any module -> B2
    "TaskRecord": m.TaskRecord,  # B2 -> App DB / B1
}


def main() -> None:
    out = ROOT / "schemas"
    out.mkdir(exist_ok=True)
    for name, model in OBJECTS.items():
        schema = model.model_json_schema()
        schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
        schema["$id"] = f"bern-easy/{m.SCHEMA_VERSION}/{name}.schema.json"
        (out / f"{name}.schema.json").write_text(
            json.dumps(schema, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    print(f"wrote {len(OBJECTS)} schemas to {out}")


if __name__ == "__main__":
    main()
