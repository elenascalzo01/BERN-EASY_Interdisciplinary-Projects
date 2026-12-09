"""Build example JSON payloads from the models (so they are always valid).

Scenario: WP3 test data, station MEDI00ITA, DOY 057 (26 Feb 2026), with the
seeded error E10 (clock file of the wrong day) -> rule R010.
Run from WP2/t2.1:  python scripts/make_examples.py
"""
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bern_easy_schema import models as m  # noqa: E402

T0 = datetime(2026, 12, 9, 10, 0, tzinfo=timezone.utc)
TID = "task_0001"
DAY = date(2026, 2, 26)


def dump(name: str, obj) -> None:
    out = ROOT / "examples"
    out.mkdir(exist_ok=True)
    (out / f"{name}.json").write_text(
        obj.model_dump_json(indent=2, exclude_none=False) + "\n", encoding="utf-8"
    )


def f(fid, ftype, name, rel, status=m.AcquisitionStatus.RECEIVED, **kw):
    return m.FileRecord(
        file_id=fid,
        file_type=ftype,
        original_name=name,
        relative_path=rel,
        acquisition_status=status,
        **kw,
    )


draft = m.ProcessingRequestDraft(
    stations=["MEDI00ITA"],
    start_date=DAY,
    end_date=DAY,
    gnss_systems=[m.GnssSystem.GPS, m.GnssSystem.GALILEO],
    sampling_interval_s=30,
    follow_up_questions=["Which processing strategy do you want (e.g. daily baseline)?"],
)
assert draft.missing_fields == ["strategy"]
dump("ProcessingRequestDraft", draft)

request = m.ProcessingRequest(
    stations=["MEDI00ITA"],
    start_date=DAY,
    end_date=DAY,
    gnss_systems=[m.GnssSystem.GPS, m.GnssSystem.GALILEO],
    sampling_interval_s=30,
    strategy="baseline_daily",
    confirmed_by_user=True,
    confirmed_at=T0,
)
dump("ProcessingRequest", request)

dump(
    "TaskRequest",
    m.TaskRequest(
        message="Process station MEDI on 26 Feb 2026, GPS + Galileo, 30 s sampling",
        files=[
            m.UploadedFile(
                filename="MEDI00ITA_R_20260570000_01D_30S_MO.crx.gz",
                size_bytes=4_200_000,
                stored_at="uploads/MEDI00ITA_R_20260570000_01D_30S_MO.crx.gz",
            )
        ],
    ),
)

sha = "a" * 64
inventory = m.FileInventory(
    task_id=TID,
    complete=True,
    files=[
        f("F0001", m.FileType.RINEX_OBSERVATION,
          "MEDI00ITA_R_20260570000_01D_30S_MO.crx.gz",
          "rinex/MEDI00ITA_R_20260570000_01D_30S_MO.rnx",
          station="MEDI00ITA", day=DAY, compression=m.Compression.HATANAKA_GZIP,
          source_kind=m.SourceKind.USER_UPLOAD, check_status=m.CheckResult.PASSED,
          checksum=m.Checksum(value=sha)),
        f("F0002", m.FileType.PRECISE_ORBIT, "COD0OPSFIN_20260570000_01D_05M_ORB.SP3.gz",
          "products/COD0OPSFIN_20260570000_01D_05M_ORB.SP3", day=DAY,
          compression=m.Compression.GZIP, source_kind=m.SourceKind.CONFIGURED_REPOSITORY,
          source_reference="https://www.aiub.unibe.ch/download/CODE/2026/",
          check_status=m.CheckResult.PASSED),
        f("F0003", m.FileType.SATELLITE_CLOCK, "COD0OPSFIN_20260600000_01D_30S_CLK.CLK.gz",
          "products/COD0OPSFIN_20260600000_01D_30S_CLK.CLK", day=date(2026, 3, 1),
          compression=m.Compression.GZIP, source_kind=m.SourceKind.CONFIGURED_REPOSITORY,
          check_status=m.CheckResult.FAILED, notes="Seeded error E10: day 060 clock."),
        f("F0004", m.FileType.ERP, "COD0OPSFIN_20260570000_01D_01D_ERP.ERP.gz",
          "products/COD0OPSFIN_20260570000_01D_01D_ERP.ERP", day=DAY,
          compression=m.Compression.GZIP, source_kind=m.SourceKind.CONFIGURED_REPOSITORY,
          check_status=m.CheckResult.PASSED),
        f("F0005", m.FileType.BIAS, "COD0OPSFIN_20260570000_01D_01D_OSB.BIA.gz",
          "products/COD0OPSFIN_20260570000_01D_01D_OSB.BIA",
          status=m.AcquisitionStatus.MISSING, day=DAY,
          source_kind=m.SourceKind.CONFIGURED_REPOSITORY),
    ],
)
dump("FileInventory", inventory)

report = m.ValidationReport(
    task_id=TID,
    generated_at=T0,
    catalogue_version="rule_catalogue draft v0.2",
    findings=[
        m.Finding(
            finding_id="V001", origin=m.FindingOrigin.RULE_VERIFIED, rule_id="R010",
            severity=m.Severity.BLOCKING, affected="F0003",
            message="Clock file is for day 060 but the campaign day is 057.",
            action="Download products for the right day",
            source="rule_catalogue R010 (tested by E10)",
        ),
        m.Finding(
            finding_id="V002", origin=m.FindingOrigin.AI_SUGGESTION,
            severity=m.Severity.INFO, affected="F0003",
            message="The CODE final clock file name encodes the day of year (0570 vs 0600).",
            action="Fetch COD0OPSFIN_20260570000_01D_30S_CLK.CLK.gz from CODE/AIUB.",
        ),
    ],
    checks_not_completed=["R016"],
)
assert not report.can_continue
dump("ValidationReport", report)

dump(
    "Explanation",
    m.Explanation(
        task_id=TID, about="V001",
        text="Orbits, clocks and ERP must cover the same day as the observations; "
             "mixing days makes the satellite positions inconsistent.",
        citations=[m.Citation(document="Bernese GNSS Software 5.4 manual",
                              version="5.4", section="(to be filled by RAG)",
                              program_or_panel="ORBGEN")],
        documentation_covers_question=True,
    ),
)

dump(
    "JobStatus",
    m.JobStatus(task_id=TID, state=m.JobState.RUNNING, current_bpe_step="GPSEST",
                log_excerpt="...", attempts=0, updated_at=T0),
)

dump(
    "ModuleError",
    m.ModuleError(code=m.ErrorCode.BLOCKING_RULE_VIOLATION, module=m.Module.B5,
                  message="1 blocking finding (R010)", step="PREPARED"),
)

record = m.TaskRecord(task_id=TID, user_id="user_01", created_at=T0,
                      request_draft=draft)
record.move_to(m.TaskState.CONFIRMED, "user confirmed request")
record.request = request
record.inventory = inventory
record.move_to(m.TaskState.PREPARED, "B4 done")
record.validation = report
record.move_to(m.TaskState.FAILED, "blocking finding R010")
for h in record.history:
    h.at = T0
dump("TaskRecord_failed_at_validation", record)
print("examples written")
