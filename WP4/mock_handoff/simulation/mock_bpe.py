"""Serial control-flow simulator. Never executes native scripts."""
import hashlib
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def emit(event, **details):
    print(json.dumps(dict(mode="MOCK_ONLY", event=event, **details)), flush=True)

def execute(root, fault):
    emit("START", process_id=os.getpid())
    if fault == "timeout":
        time.sleep(20)
    package = read(root / "package.json")
    if package.get("ready_for_handoff") is not False or not package["mock_ready"]:
        raise ValueError("UNSAFE_MODE")
    entries = package["configuration_inventory"]
    if {r["name"] for r in entries} != {"PCF", "STA", "ABB"}:
        raise ValueError("CONFIG_SET")
    configs = {}
    for entry in entries:
        path = root / (entry["name"] + ".mock.json")
        if digest(path) != entry["sha256"]:
            raise ValueError("CONFIG_CHANGED")
        configs[entry["name"]] = read(path)
    plan = configs["PCF"]
    if plan["session"] not in ("0100", "0101") or plan["variables"]["V_SATSYS"] != "GRE":
        raise ValueError("SESSION_OR_SYSTEMS")
    emit("CONFIG_READ", session=plan["session"], variables=len(plan["variables"]))
    stations = configs["STA"]["stations"]
    aliases = configs["ABB"]["aliases"]
    if set(stations) != set(aliases) or len(set(aliases.values())) != len(stations):
        raise ValueError("STATION_MAP")
    if not package["inputs"]:
        raise ValueError("NO_INPUT")
    for item in package["inputs"]:
        path = (root / item["path"]).resolve()
        if root not in path.parents or not path.is_file():
            raise ValueError("INPUT_PATH")
        if digest(path) != item["sha256"]:
            raise ValueError("INPUT_CHANGED")
    if plan["steps"] != read(HERE / "fixtures/steps.json"):
        raise ValueError("PLAN_CHANGED")
    done = []
    for step in plan["steps"]:
        pid = step["pid"]
        if pid in done or step.get("wait") != (done[-1] if done else None):
            raise ValueError("DEPENDENCY")
        if fault == "step_error" and pid == 421:
            emit("FAILED", pid=pid, reason="INJECTED_421")
            return 21
        done.append(pid)
        emit("STEP_OK", pid=pid, script=step["script"])
    emit("MOCK_DONE", completed=done)
    return 0

if __name__ == "__main__":
    try:
        sys.exit(execute(Path(sys.argv[1]).resolve(), sys.argv[2]))
    except (OSError, ValueError, KeyError, TypeError) as error:
        emit("FAILED", reason=str(error))
        sys.exit(12)
