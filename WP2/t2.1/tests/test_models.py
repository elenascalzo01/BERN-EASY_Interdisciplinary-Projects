import json
import sys
from datetime import date
from pathlib import Path

import pytest
from pydantic import ValidationError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bern_easy_schema import models as m  # noqa: E402

DAY = date(2026, 2, 26)


def confirmed(**over):
    base = dict(
        stations=["MEDI00ITA"], start_date=DAY, end_date=DAY,
        gnss_systems=[m.GnssSystem.GPS], sampling_interval_s=30,
        strategy="baseline_daily", confirmed_by_user=True,
    )
    base.update(over)
    return m.ProcessingRequest(**base)


# --- request (FREQ_01, R3) --------------------------------------------------
def test_draft_reports_missing_fields():
    d = m.ProcessingRequestDraft(stations=["MEDI"], start_date=DAY)
    assert d.missing_fields == ["end_date", "gnss_systems", "sampling_interval_s", "strategy"]


def test_draft_rejects_unknown_field_from_llm():
    with pytest.raises(ValidationError):
        m.ProcessingRequestDraft(station=["MEDI"])  # typo in tool output


def test_request_needs_user_confirmation():
    with pytest.raises(ValidationError):
        confirmed(confirmed_by_user=False)


@pytest.mark.parametrize("over", [
    dict(stations=["medi"]), dict(stations=["MEDI", "MEDI"]),
    dict(end_date=date(2026, 2, 25)), dict(sampling_interval_s=0),
    dict(stations=[]),
])
def test_request_rejects_bad_values(over):
    with pytest.raises(ValidationError):
        confirmed(**over)


def test_request_days():
    r = confirmed(end_date=date(2026, 3, 1))
    assert len(r.days) == 4  # 26,27,28 Feb + 1 Mar 2026 (not a leap year)


def test_empty_task_request_rejected():
    with pytest.raises(ValidationError):
        m.TaskRequest()


# --- findings (UREQ_04) -----------------------------------------------------
def finding(**over):
    base = dict(finding_id="V1", origin=m.FindingOrigin.RULE_VERIFIED, rule_id="R010",
                severity=m.Severity.BLOCKING, affected="F0003", message="x", action="y")
    base.update(over)
    return m.Finding(**base)


def test_rule_verified_needs_rule_id():
    with pytest.raises(ValidationError):
        finding(rule_id=None)
    with pytest.raises(ValidationError):
        finding(rule_id="X1")


def test_ai_suggestion_has_no_rule_id_and_cannot_block():
    with pytest.raises(ValidationError):
        finding(origin=m.FindingOrigin.AI_SUGGESTION)  # still has rule_id
    with pytest.raises(ValidationError):
        finding(origin=m.FindingOrigin.AI_SUGGESTION, rule_id=None)  # blocking
    ok = finding(origin=m.FindingOrigin.AI_SUGGESTION, rule_id=None,
                 severity=m.Severity.WARNING)
    assert ok.rule_id is None


def test_report_can_continue_only_without_failed_blocking():
    rep = m.ValidationReport(task_id="t", findings=[finding()])
    assert not rep.can_continue
    rep2 = m.ValidationReport(task_id="t", findings=[finding(severity=m.Severity.WARNING)])
    assert rep2.can_continue


# --- files / paths ----------------------------------------------------------
@pytest.mark.parametrize("p", ["/etc/passwd", "C:\\x", "../x", "a/../../x"])
def test_paths_must_be_workspace_relative(p):
    with pytest.raises(ValidationError):
        m.UploadedFile(filename="a", size_bytes=1, stored_at=p)


def test_inventory_rejects_duplicate_ids():
    rec = dict(file_type=m.FileType.ERP, original_name="a", relative_path="rinex/a",
               source_kind=m.SourceKind.USER_UPLOAD,
               acquisition_status=m.AcquisitionStatus.RECEIVED)
    with pytest.raises(ValidationError):
        m.FileInventory(task_id="t", files=[m.FileRecord(file_id="F1", **rec),
                                            m.FileRecord(file_id="F1", **rec)])


# --- B6 gate and package ----------------------------------------------------
def test_handoff_blocked_by_open_blocking_finding():
    rep = m.ValidationReport(task_id="t", findings=[finding()])
    with pytest.raises(ValidationError):
        m.HandoffToB6(task_id="t", request=confirmed(),
                      workspace=m.WorkspaceInfo(app_root="/data/workspace/t"),
                      inventory=m.FileInventory(task_id="t"), validation=rep)


def test_package_ready_rules():
    with pytest.raises(ValidationError):
        m.CampaignPackage(task_id="t", ready_for_handoff=True)
    with pytest.raises(ValidationError):
        m.CampaignPackage(task_id="t", ready_for_handoff=True,
                          campaign_relative_path="campaign/C1", blocking_findings=[finding()])
    assert m.CampaignPackage(task_id="t", ready_for_handoff=True,
                             campaign_relative_path="campaign/C1").ready_for_handoff


# --- explanation (FREQ_06) --------------------------------------------------
def test_explanation_claiming_coverage_needs_citation():
    with pytest.raises(ValidationError):
        m.Explanation(task_id="t", about="V1", text="x", documentation_covers_question=True)
    ok = m.Explanation(task_id="t", about="V1", text="The manual does not cover this.",
                       documentation_covers_question=False)
    assert ok.origin is m.FindingOrigin.AI_SUGGESTION


# --- state machine (FREQ_10) -------------------------------------------------
def test_happy_path():
    t = m.TaskRecord(task_id="t", user_id="u")
    for s in (m.TaskState.CONFIRMED, m.TaskState.PREPARED, m.TaskState.VALIDATED,
              m.TaskState.GENERATED, m.TaskState.RUNNING, m.TaskState.DONE):
        t.move_to(s)
    assert t.state is m.TaskState.DONE and len(t.history) == 6


def test_cannot_skip_states_or_leave_done():
    t = m.TaskRecord(task_id="t", user_id="u")
    with pytest.raises(ValueError):
        t.move_to(m.TaskState.VALIDATED)
    assert not m.TRANSITIONS[m.TaskState.DONE]


def test_failed_resumes_only_at_failed_step():
    t = m.TaskRecord(task_id="t", user_id="u")
    t.move_to(m.TaskState.CONFIRMED)
    t.move_to(m.TaskState.PREPARED)
    t.move_to(m.TaskState.FAILED, "B5 blocking")
    assert t.failed_step is m.TaskState.PREPARED
    with pytest.raises(ValueError):
        t.move_to(m.TaskState.CONFIRMED)  # not "from scratch"
    t.move_to(m.TaskState.PREPARED)
    assert t.failed_step is None


def test_every_state_has_transition_entry():
    assert set(m.TRANSITIONS) == set(m.TaskState)


# --- generated artefacts stay in sync ---------------------------------------
def test_schema_files_are_up_to_date():
    for p in (ROOT / "schemas").glob("*.schema.json"):
        name = p.name.removesuffix(".schema.json")
        fresh = getattr(m, name).model_json_schema()
        stored = json.loads(p.read_text(encoding="utf-8"))
        stored.pop("$schema"), stored.pop("$id")
        assert stored == fresh, f"{p.name} is stale: run scripts/export_schemas.py"


def test_examples_validate_against_models():
    for p in (ROOT / "examples").glob("*.json"):
        name = p.stem.split("_")[0]
        getattr(m, name).model_validate_json(p.read_text(encoding="utf-8"))


# --- alignment with WP4/T4.1 --------------------------------------------------
import json
from pathlib import Path

T41 = Path(__file__).resolve().parents[3] / "WP4" / "t4.1" / "data"


def _record(ftype, fid="F1"):
    return m.FileRecord(file_id=fid, file_type=ftype, original_name="a", relative_path="rinex/a",
                        source_kind=m.SourceKind.USER_UPLOAD,
                        acquisition_status=m.AcquisitionStatus.RECEIVED)


def test_every_file_type_has_a_mapping_entry():
    assert set(m.FILE_TYPE_TO_CATALOGUE_ID) == set(m.FileType)


@pytest.mark.skipif(not (T41 / "file_catalogue.json").exists(), reason="WP4/t4.1 not in this checkout")
def test_mapped_ids_exist_in_t41_catalogue():
    ids = set()

    def walk(o):
        if isinstance(o, dict):
            ids.update(v for k, v in o.items() if k in ("file_type_id", "id") and isinstance(v, str))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(json.loads((T41 / "file_catalogue.json").read_text(encoding="utf-8")))
    missing = {v for v in m.FILE_TYPE_TO_CATALOGUE_ID.values() if v} - ids
    assert not missing, missing


def test_file_record_to_t41_has_exactly_the_contract_fields_and_rejects_unmapped_types():
    rec = _record(m.FileType.ERP).to_t41()
    assert rec["file_type_id"] == "eop_external"
    if (T41 / "handoff_contract.json").exists():
        contract = json.loads((T41 / "handoff_contract.json").read_text(encoding="utf-8"))
        assert set(rec) == set(contract["file_record_fields"])
    with pytest.raises(ValueError):
        _record(m.FileType.PANEL).to_t41()


def test_handoff_to_t41_uses_contract_field_names():
    h = m.HandoffToB6(
        task_id="t", request=confirmed(), workspace=m.WorkspaceInfo(app_root="/data/workspace/t"),
        inventory=m.FileInventory(task_id="t", files=[_record(m.FileType.ERP), _record(m.FileType.PANEL, "F2")]),
        validation=m.ValidationReport(task_id="t"))
    out = h.to_t41()
    if (T41 / "handoff_contract.json").exists():
        contract = json.loads((T41 / "handoff_contract.json").read_text(encoding="utf-8"))
        assert {f["field"] for f in contract["fields"]} <= set(out)
    assert out["request"]["systems"] == ["G"] and out["request"]["sampling_seconds"] == 30
    assert out["workspace"]["path_mapping_status"] == "not_confirmed"
    assert [f["file_type_id"] for f in out["inventory"]] == ["eop_external"]  # panel left out
    assert out["validation"]["can_generate_configuration"] is True
