"""Offline B6/B7 simulation. Python 3.9+, standard library only."""
import csv
import re
from datetime import date
from string import Template
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from mock_bpe import digest, read

BASE = Path(__file__).resolve().parent
F = BASE / "fixtures"
PIDS = [401,411,412,421,422,431,432,441,442,443,899]
CASES = {
    "tutorial": "MOCK_DONE",
    "template_swap": "MOCK_DONE",
    "wp2_block": "BLOCK_R010",
    "inconsistent": "BLOCK_INVENTORY",
    "missing": "MISSING_INPUT",
    "empty_config": "CONFIG_SET",
    "wrong_path": "INPUT_PATH",
    "changed_config": "CONFIG_CHANGED",
    "step_error": "INJECTED_421",
    "timeout": "TIMEOUT",
}

def write(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")

def simulate(case, folder, row):
    folder.mkdir()
    if case == "wp2_block":
        report = read(F / "ValidationReport.json")
        inventory = read(F / "FileInventory.json")
        request = read(F / "ProcessingRequest.json")
        if report["task_id"] != inventory["task_id"] or not request["confirmed_by_user"]:
            return "REQUEST_ERROR"
        # Check the team's small example against a frozen WP3 filename list.
        names = {Path(path).name for path in read(F / "wp3_paths.json")}
        expected_day = date.fromisoformat(request["start_date"]).strftime("%Y%j")
        mismatches = []
        for record in inventory["files"]:
            name = record["original_name"]
            match = re.search(r"_(\d{7})\d{4}_", name)
            if name not in names or not match:
                return "UNRECOGNISED_NAME"
            if match[1] != expected_day:
                mismatches.append(record["file_id"])
        write(folder / "date_check.json", dict(requested_day=expected_day,
              matched_names=len(inventory["files"]), wrong_day=mismatches))
        if mismatches != ["F0003"]:
            return "UNEXPECTED_DATE_RESULT"
        for finding in report["findings"]:
            if finding.get("affected") not in mismatches:
                continue
            if finding["severity"] == "blocking" and finding["result"] == "failed":
                write(folder / "blocked.json", finding)
                return "BLOCK_" + finding["rule_id"]
        return "UNEXPECTED_CLEAR"
    if case == "inconsistent":
        h = read(F / "inconsistent.json")
        contract = read(F / "handoff_contract.json")
        if any(f["field"] not in h for f in contract["fields"] if f["required"]):
            return "BAD_CONTRACT"
        bad = [i["file_id"] for i in h["inventory"]
               if i["check_status"] != "passed" or i["acquisition_status"] != "received"]
        if bad:
            write(folder / "blocked.json", {"inventory_rejected": bad, "report": h["validation"]})
            return "BLOCK_INVENTORY"
        return "UNEXPECTED_CLEAR"

    root = folder / "INTRO_MOCK"
    raw = root / "RAW"
    raw.mkdir(parents=True)
    inputs = []
    stations = ["BRST", "MATE"]
    for name in stations + ["ORBIT", "CLOCK", "ERP", "BIAS"]:
        src = F / (name + ".stub.json")
        if case == "missing" and name == "CLOCK":
            src = folder / "absent.json"
        if not src.is_file():
            return "MISSING_INPUT"
        item = read(src)
        if item["day"] != "2023-01-10" or item["id"] != name or not item["synthetic"]:
            return "BAD_FIXTURE"
        dst = raw / src.name
        shutil.copyfile(src, dst)
        inputs.append({"path": dst.relative_to(root).as_posix(), "sha256": digest(src)})
    with (F / "pcf_variable_catalogue.csv").open(encoding="utf-8-sig") as file:
        variables = {r["native_name"]:r["tutorial_example_value"] for r in csv.DictReader(file)}
    if len(variables) != 22:
        return "BAD_CATALOGUE"
    configs = {
        "PCF": {"session":"0100", "year":2023, "variables":variables, "steps":read(F/"steps.json")},
        "STA": {"stations":stations},
        "ABB": {"aliases":{"BRST":"B1","MATE":"M1"}}
    }
    if case == "template_swap":
        original = configs["PCF"]
        write(folder / "reference.mock.json", original)
        values = dict(original)
        # A session-only probe of template substitution, not a second day of data.
        values["session"] = "0101"
        text = Template((F / "PCF.mock.tpl").read_text(encoding="utf-8"))
        rendered = json.loads(text.substitute({k:json.dumps(v) for k,v in values.items()}))
        if rendered != values or rendered == original:
            return "RENDER_FAILED"
        configs["PCF"] = rendered
    records = []
    for name, data in configs.items():
        path = root / (name + ".mock.json")
        write(path, dict(mode="MOCK_ONLY", **data))
        records.append({"name":name, "path":path.name, "sha256":digest(path)})
    if case == "empty_config":
        records = []
    if case == "wrong_path":
        inputs[0]["path"] = "WRONG/BRST.stub.json"
    if case == "changed_config":
        write(root / "PCF.mock.json", {"modified":True})
    write(root / "package.json", dict(task_id=case, mode="MOCK_ONLY", mock_ready=True,
          ready_for_handoff=False, configuration_inventory=records, inputs=inputs))
    log = folder / "events.jsonl"
    row["launched"] = True
    with log.open("wb") as stream:
        try:
            proc = subprocess.run([sys.executable, "-B", str(BASE/"mock_bpe.py"), str(root), case],
                cwd=folder, stdout=stream, stderr=subprocess.STDOUT,
                timeout=2 if case == "timeout" else 15, check=False)
            row["exit_code"] = proc.returncode
        except subprocess.TimeoutExpired:
            return "TIMEOUT" if b'"START"' in log.read_bytes() else "NO_START"
    events = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    steps = [e["pid"] for e in events if e["event"] == "STEP_OK"]
    row["completed_steps"] = steps
    last = events[-1]
    if events[0]["event"] != "START":
        return "BAD_START"
    if proc.returncode == 0:
        expected_session = "0101" if case == "template_swap" else "0100"
        if not any(e.get("event") == "CONFIG_READ" and e.get("session") == expected_session for e in events):
            return "SESSION_NOT_CONFIRMED"
        if last["event"] == "MOCK_DONE" and steps == PIDS and last["completed"] == PIDS:
            return "MOCK_DONE"
        return "INCOMPLETE"
    if proc.returncode == 21 and steps == PIDS[:3] and last.get("pid") == 421:
        return last["reason"]
    if proc.returncode == 12 and not steps:
        return last["reason"]
    return "UNEXPECTED_EXIT"

def main():
    out = Path(tempfile.mkdtemp(prefix="run_", dir=BASE)).resolve()
    rows = []
    print("MOCK ONLY | No Bernese or GNSS processing")
    for case, expected in CASES.items():
        row = dict(case=case, expected=expected, launched=False, exit_code=None)
        try:
            actual = simulate(case, out / case, row)
        except Exception as exc:
            actual = "ERROR " + repr(exc)
        row.update(observed=actual, passed=actual==expected)
        write(out / case / "result.json", row)
        rows.append(row)
        print("PASS" if row["passed"] else "FAIL", case, actual)
    passed = sum(r["passed"] for r in rows)
    write(out / "results.json", dict(mode="MOCK_ONLY", bernese_executed=False, tests=rows))
    lines = ["# Preliminary Hand-off Test — Results", "", f"**{passed}/{len(rows)} expected outcomes observed.**",
        "", "Python subprocess simulation only. No Bernese launch, native file acceptance or GNSS solution.",
        "", "| Case | Expected | Observed | Child started | Exit | Verdict |",
        "|---|---|---|---|---|---|"]
    for r in rows:
        lines.append("| {} | {} | {} | {} | {} | {} |".format(r["case"],r["expected"],r["observed"],
            r["launched"],r["exit_code"] if r["exit_code"] is not None else "-", "PASS" if r["passed"] else "FAIL"))
    lines += ["", "A PASS on a negative test means the expected failure was caught.",
        "The timeout case terminates the child. No normal exit code is expected.",
        "See tutorial/events.jsonl for the ordered control trace and step_error/events.jsonl for the injected stop."]
    (out/"report.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    print(f"{passed}/{len(rows)} |", out)
    return int(passed != len(rows))

if __name__ == "__main__":
    sys.exit(main())
