"""Check this research draft only; never generates or executes Bernese files."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))

def main():
    for path in ROOT.rglob("*.json"):
        json.loads(path.read_text(encoding="utf-8"))
    pairs = [("pcf_variable_catalogue", "variables"),
             ("station_field_catalogue", "fields"),
             ("application_parameter_mapping", "mappings")]
    counts = []
    for stem, key in pairs:
        records = read("data/" + stem + ".json")[key]
        with (ROOT / ("data/" + stem + ".csv")).open(encoding="utf-8-sig", newline="") as handle:
            exported = list(csv.DictReader(handle))
        expected = [{k: str(v) for k, v in row.items()} for row in records]
        if exported != expected:
            raise ValueError("JSON/CSV mismatch: " + stem)
        id_key = "app_parameter" if key == "mappings" else "field_id"
        if len({r[id_key] for r in records}) != len(records):
            raise ValueError("Duplicate identifiers: " + stem)
        counts.append(len(records))
    manifest = read("templates/template_manifest.json")
    if manifest["native_templates_available"] is not False:
        raise ValueError("This draft has no verified native templates")
    for family in manifest["families"]:
        if family["native_template_path"] is not None or family["file_compatible"] or family["runtime_verified"]:
            raise ValueError("Unsupported compatibility claim")
        spec = read(family["specification_path"])
        if spec["family"] != family["family"] or spec["native_template_path"] is not None:
            raise ValueError("Inconsistent skeleton specification")
    baseline = read("data/baseline_case.json")
    if baseline["can_generate_native_configuration"] or baseline["can_run_bernese"]:
        raise ValueError("Unsupported baseline readiness claim")
    print("PASS: draft JSON, catalogue mirrors, identifiers and draft-only guards.")
    print("Records: %s PCF variables; %s station concepts; %s application mappings." % tuple(counts))
    print("NOT checked: actual native files, scientific correctness, rendering or Bernese execution.")

if __name__ == "__main__":
    main()
