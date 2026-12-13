"""BERN-EASY data contracts (T2.1).

Every object that crosses a block boundary in the PDR architecture (B1..B7) is
defined here once, as a Pydantic v2 model. The JSON Schemas in ``schemas/`` are
generated from these models (``scripts/export_schemas.py``); do not edit them
by hand.

Design rules (from SysReq v2 and the PDR):
  * B2 is the only orchestrator. Modules exchange these objects through B2 and
    never call each other (FREQ_10).
  * The LLM never decides pass/fail. A finding is either ``rule_verified``
    (deterministic B5 rule, has a rule ID) or ``ai_suggestion`` (B3, no rule ID)
    (UREQ_04).
  * An LLM extraction may be partial (``ProcessingRequestDraft``); only a
    user-confirmed, complete ``ProcessingRequest`` may leave the DRAFT state
    (FREQ_01, risk R3).
  * Paths are relative to the task workspace, never arbitrary absolute paths.
"""
from __future__ import annotations

import re
from datetime import date, datetime, timezone
from enum import Enum
from typing import Annotated, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

SCHEMA_VERSION = "0.1.0"

# --------------------------------------------------------------------------- #
# Enumerations
# --------------------------------------------------------------------------- #


class TaskState(str, Enum):
    """Task lifecycle kept by B2 (PDR, "Error handling" slide)."""

    DRAFT = "DRAFT"
    CONFIRMED = "CONFIRMED"
    PREPARED = "PREPARED"
    VALIDATED = "VALIDATED"
    GENERATED = "GENERATED"
    RUNNING = "RUNNING"
    DONE = "DONE"
    FAILED = "FAILED"


class GnssSystem(str, Enum):
    GPS = "G"
    GLONASS = "R"
    GALILEO = "E"
    BEIDOU = "C"
    QZSS = "J"


class Severity(str, Enum):
    """FREQ_05: blocking errors, warnings and informational findings."""

    BLOCKING = "blocking"
    WARNING = "warning"
    INFO = "info"


class FindingOrigin(str, Enum):
    """UREQ_04: rule-verified results are distinguishable from AI suggestions."""

    RULE_VERIFIED = "rule_verified"
    AI_SUGGESTION = "ai_suggestion"


class CheckResult(str, Enum):
    """T4.1 contract: computing a check is not the same as passing it."""

    PASSED = "passed"
    FAILED = "failed"
    NOT_CHECKED = "not_checked"


class AcquisitionStatus(str, Enum):
    """FREQ_02: which files were received, missing or inaccessible."""

    RECEIVED = "received"
    MISSING = "missing"
    INACCESSIBLE = "inaccessible"
    NOT_CHECKED = "not_checked"


class SourceKind(str, Enum):
    USER_UPLOAD = "user_upload"
    CONFIGURED_REPOSITORY = "configured_repository"  # CODE/AIUB, IGS, CDDIS
    REVIEWED_REFERENCE = "reviewed_reference"
    GENERATED = "generated"
    ILLUSTRATIVE = "illustrative"


class FileType(str, Enum):
    """Input/output file families (names follow WP3 test data and T4.1 catalogue)."""

    RINEX_OBSERVATION = "rinex_observation"
    RINEX_NAVIGATION = "rinex_navigation"
    PRECISE_ORBIT = "precise_orbit"  # *_ORB.SP3
    SATELLITE_CLOCK = "satellite_clock"  # *_CLK.CLK
    ERP = "erp"  # *_ERP.ERP
    BIAS = "bias"  # *_OSB.BIA
    STATION_INFO = "station_info"  # STA
    ABBREVIATION = "abbreviation"  # ABB
    PCF = "pcf"
    PANEL = "panel"
    REPORT = "report"
    OTHER = "other"


# Translation to the WP4/T4.1 file catalogue (data/file_catalogue.json). None = no catalogue entry yet,
# such files are not handed to B6.
FILE_TYPE_TO_CATALOGUE_ID: dict[FileType, Optional[str]] = {
    FileType.RINEX_OBSERVATION: "rinex_observation",
    FileType.RINEX_NAVIGATION: "rinex_navigation",
    FileType.PRECISE_ORBIT: "precise_orbit",
    FileType.SATELLITE_CLOCK: "clock_external",
    FileType.ERP: "eop_external",
    FileType.BIAS: "bias_external",
    FileType.STATION_INFO: "station_info",
    FileType.ABBREVIATION: "abbreviations",
    FileType.PCF: "pcf",
    FileType.PANEL: None,
    FileType.REPORT: None,
    FileType.OTHER: None,
}


class Compression(str, Enum):
    NONE = "none"
    GZIP = "gzip"
    HATANAKA_GZIP = "hatanaka_gzip"  # .crx.gz
    UNIX_COMPRESS = "unix_compress"  # .Z


class JobState(str, Enum):
    NOT_STARTED = "not_started"
    QUEUED = "queued"
    RUNNING = "running"
    FINISHED = "finished"
    ERROR = "error"


class ErrorCode(str, Enum):
    """Typed module errors (PDR "Error handling" table)."""

    REQUEST_INCOMPLETE = "request_incomplete"  # B3 + Pydantic
    FILE_MISSING_OR_CORRUPT = "file_missing_or_corrupt"  # B4
    BLOCKING_RULE_VIOLATION = "blocking_rule_violation"  # B5
    TEMPLATE_RENDER_ERROR = "template_render_error"  # B6
    BPE_STEP_ERROR = "bpe_step_error"  # B7
    LLM_UNAVAILABLE = "llm_unavailable"  # B2 (Claude API down / timeout)
    INVALID_TRANSITION = "invalid_transition"  # B2


class Module(str, Enum):
    B1 = "B1"
    B2 = "B2"
    B3 = "B3"
    B4 = "B4"
    B5 = "B5"
    B6 = "B6"
    B7 = "B7"


# --------------------------------------------------------------------------- #
# Shared helpers
# --------------------------------------------------------------------------- #

RelativePath = Annotated[
    str,
    Field(
        description="Path relative to the task workspace. No drive letter, no "
        "leading slash, no '..' segments.",
        examples=["rinex/MEDI00ITA_R_20260570000_01D_30S_MO.rnx"],
    ),
]

# 4-char IGS site code (MEDI) or 9-char RINEX 3 station ID (MEDI00ITA).
_STATION_RE = re.compile(r"^[A-Z0-9]{4}([0-9]{2}[A-Z]{3})?$")
_RULE_ID_RE = re.compile(r"^R\d{3}$")


def _check_relative(path: str) -> str:
    if re.match(r"^([A-Za-z]:|[\\/])", path) or ".." in re.split(r"[\\/]", path):
        raise ValueError(f"path must be relative to the task workspace: {path!r}")
    return path


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class _Model(BaseModel):
    """Base: reject unknown fields so typos in LLM tool output fail loudly."""

    model_config = ConfigDict(extra="forbid", use_enum_values=False)


# --------------------------------------------------------------------------- #
# B1 -> B2   TaskRequest
# --------------------------------------------------------------------------- #


class UploadedFile(_Model):
    filename: str = Field(description="Original file name, kept unchanged.")
    size_bytes: int = Field(ge=0)
    stored_at: RelativePath = Field(description="Location under uploads/.")

    @model_validator(mode="after")
    def _rel(self) -> "UploadedFile":
        _check_relative(self.stored_at)
        return self


class TaskRequest(_Model):
    """User sends a message and/or files (REST POST, JSON + file upload)."""

    task_id: Optional[str] = Field(
        default=None, description="Absent when the user starts a new task."
    )
    message: Optional[str] = Field(default=None, max_length=8000)
    files: list[UploadedFile] = Field(default_factory=list)

    @model_validator(mode="after")
    def _not_empty(self) -> "TaskRequest":
        if not self.message and not self.files:
            raise ValueError("a request needs a message or at least one file")
        return self


# --------------------------------------------------------------------------- #
# B2 <-> B3   ProcessingRequest (what the LLM extracts)
# --------------------------------------------------------------------------- #


class ProcessingRequestDraft(_Model):
    """Partial extraction returned by the LLM tool call (task state DRAFT).

    Every field is optional so the model can return what it understood.
    ``missing_fields`` is computed by B2, not trusted from the LLM.
    """

    stations: Optional[list[str]] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    gnss_systems: Optional[list[GnssSystem]] = None
    sampling_interval_s: Optional[float] = Field(default=None, gt=0, le=86400)
    strategy: Optional[str] = Field(
        default=None,
        description="Identifier of a reviewed strategy (e.g. 'baseline_daily'); "
        "never free-form processing logic.",
    )
    follow_up_questions: list[str] = Field(
        default_factory=list,
        description="Questions B3 proposes to the user for missing/ambiguous fields.",
    )

    @property
    def missing_fields(self) -> list[str]:
        required = (
            "stations",
            "start_date",
            "end_date",
            "gnss_systems",
            "sampling_interval_s",
            "strategy",
        )
        return [f for f in required if not getattr(self, f)]

    @model_validator(mode="after")
    def _consistent(self) -> "ProcessingRequestDraft":
        if self.stations:
            bad = [s for s in self.stations if not _STATION_RE.match(s)]
            if bad:
                raise ValueError(f"invalid station identifier(s): {bad}")
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date is before start_date")
        return self


class ProcessingRequest(_Model):
    """Complete, user-confirmed request. Required to leave DRAFT (FREQ_01)."""

    stations: list[str] = Field(min_length=1)
    start_date: date
    end_date: date
    gnss_systems: list[GnssSystem] = Field(min_length=1)
    sampling_interval_s: float = Field(gt=0, le=86400)
    strategy: str = Field(min_length=1)
    confirmed_by_user: Literal[True] = Field(
        description="Must be literally true: no AI-only confirmation (risk R3)."
    )
    confirmed_at: datetime = Field(default_factory=_utcnow)

    @model_validator(mode="after")
    def _consistent(self) -> "ProcessingRequest":
        bad = [s for s in self.stations if not _STATION_RE.match(s)]
        if bad:
            raise ValueError(f"invalid station identifier(s): {bad}")
        if len(set(self.stations)) != len(self.stations):
            raise ValueError("duplicate stations")
        if self.end_date < self.start_date:
            raise ValueError("end_date is before start_date")
        return self

    @property
    def days(self) -> list[date]:
        from datetime import timedelta

        n = (self.end_date - self.start_date).days + 1
        return [self.start_date + timedelta(days=i) for i in range(n)]


# --------------------------------------------------------------------------- #
# B2 -> B4   FileInventory
# --------------------------------------------------------------------------- #


class Checksum(_Model):
    algorithm: Literal["sha256", "md5"] = "sha256"
    value: str = Field(pattern=r"^[0-9a-f]{32,64}$")


class FileRecord(_Model):
    """One file in the session workspace (extends the T4.1 file_record_fields)."""

    file_id: str = Field(description="Unique within the task, e.g. 'F0007'.")
    file_type: FileType
    original_name: str = Field(description="Name as published/uploaded; never edited.")
    relative_path: RelativePath
    runtime_path: Optional[str] = Field(
        default=None,
        description="Path as seen by Bernese; null until confirmed in the real "
        "execution environment (T4.1 hand-off contract).",
    )
    station: Optional[str] = Field(default=None, description="Station ID if applicable.")
    day: Optional[date] = Field(default=None, description="Observation/product day.")
    compression: Compression = Compression.NONE
    source_kind: SourceKind
    source_reference: Optional[str] = Field(
        default=None, description="URL or note for downloaded/reference files."
    )
    acquisition_status: AcquisitionStatus
    check_status: CheckResult = CheckResult.NOT_CHECKED
    checksum: Optional[Checksum] = None
    notes: str = ""

    @model_validator(mode="after")
    def _rel(self) -> "FileRecord":
        _check_relative(self.relative_path)
        return self

    @property
    def file_type_id(self) -> Optional[str]:
        """T4.1 catalogue ID for this file type (None if the catalogue has no entry)."""
        return FILE_TYPE_TO_CATALOGUE_ID[self.file_type]

    def to_t41(self) -> dict:
        """The record in T4.1 ``file_record_fields`` shape (names and values as in handoff_contract.json)."""
        if self.file_type_id is None:
            raise ValueError(f"file type {self.file_type.value!r} has no T4.1 catalogue ID")
        return {
            "file_id": self.file_id,
            "file_type_id": self.file_type_id,
            "relative_path": self.relative_path,
            "runtime_path": self.runtime_path,
            "source_kind": self.source_kind.value,
            "acquisition_status": self.acquisition_status.value,
            "check_status": self.check_status.value,
            "checksum": self.checksum.model_dump() if self.checksum else None,
            "source_reference": self.source_reference,
            "notes": self.notes,
        }


class FileInventory(_Model):
    task_id: str
    files: list[FileRecord] = Field(default_factory=list)
    complete: bool = Field(
        default=False,
        description="True when every file required by the confirmed request is "
        "either received or explicitly flagged missing.",
    )

    @model_validator(mode="after")
    def _unique_ids(self) -> "FileInventory":
        ids = [f.file_id for f in self.files]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate file_id in inventory")
        return self

    def by_status(self, status: AcquisitionStatus) -> list[FileRecord]:
        return [f for f in self.files if f.acquisition_status == status]


# --------------------------------------------------------------------------- #
# B2 -> B5   ValidationReport
# --------------------------------------------------------------------------- #


class Finding(_Model):
    """One finding. Fields = the UREQ_04 triple (item, severity, action) + origin."""

    finding_id: str
    origin: FindingOrigin
    rule_id: Optional[str] = Field(
        default=None,
        description="Rule catalogue ID (R001..). Required for rule_verified, "
        "forbidden for ai_suggestion.",
    )
    severity: Severity
    result: CheckResult = CheckResult.FAILED
    affected: str = Field(
        description="File (file_id or path) or setting the finding refers to."
    )
    message: str
    action: str = Field(description="Recommended action for the user (UREQ_04).")
    source: Optional[str] = Field(
        default=None,
        description="Where the rule/advice comes from (RINEX spec, Bernese "
        "manual section, ...).",
    )

    @model_validator(mode="after")
    def _origin_rules(self) -> "Finding":
        if self.origin is FindingOrigin.RULE_VERIFIED:
            if not self.rule_id or not _RULE_ID_RE.match(self.rule_id):
                raise ValueError("rule_verified findings need a rule_id like 'R004'")
        else:
            if self.rule_id is not None:
                raise ValueError("ai_suggestion findings must not carry a rule_id")
            if self.severity is Severity.BLOCKING:
                raise ValueError(
                    "the LLM cannot raise a blocking finding; only B5 rules decide"
                )
        return self


class ValidationReport(_Model):
    task_id: str
    generated_at: datetime = Field(default_factory=_utcnow)
    catalogue_version: Optional[str] = Field(
        default=None, description="Version of the rule catalogue used by B5."
    )
    findings: list[Finding] = Field(default_factory=list)
    checks_not_completed: list[str] = Field(
        default_factory=list,
        description="Rule IDs or checks that could not run (FREQ_03, FREQ_05).",
    )

    @property
    def blocking(self) -> list[Finding]:
        return [
            f
            for f in self.findings
            if f.severity is Severity.BLOCKING and f.result is CheckResult.FAILED
        ]

    @property
    def can_continue(self) -> bool:
        """FREQ_05: whether preparation can continue (no failed blocking rule)."""
        return not self.blocking


# --------------------------------------------------------------------------- #
# B2 -> B6   CampaignPackage (+ hand-off contract from B4/B5)
# --------------------------------------------------------------------------- #


class WorkspaceInfo(_Model):
    app_root: str = Field(description="Workspace root as seen by the app container.")
    bernese_root: Optional[str] = Field(
        default=None,
        description="Same root as seen by Bernese; null until confirmed (T4.1).",
    )


class HandoffToB6(_Model):
    """B2 -> B6 input. Aligned with WP4/t4.1 handoff_contract.json (v1.0)."""

    task_id: str
    request: ProcessingRequest
    workspace: WorkspaceInfo
    inventory: FileInventory
    validation: ValidationReport
    contract_status: Literal["proposal_pending_team_review", "approved"] = (
        "proposal_pending_team_review"
    )

    @model_validator(mode="after")
    def _only_if_clear(self) -> "HandoffToB6":
        if not self.validation.can_continue:
            raise ValueError("B6 must not run while blocking findings are open")
        return self

    def to_t41(self) -> dict:
        """The hand-off in the exact field names of WP4/t4.1 ``handoff_contract.json`` (v1.0).

        WP2 keeps its own names internally (``gnss_systems``, ``strategy``, ...); this is the single
        place that renames them, so B6/T4.3 can be written against T4.1 alone. Files without a
        catalogue ID (panel, report, other) are left out.
        """
        r = self.request
        return {
            "task_id": self.task_id,
            "contract_status": self.contract_status,
            "request": {
                "confirmation_status": "confirmed",
                "workflow_id": r.strategy,
                "stations": list(r.stations),
                "start_date": r.start_date.isoformat(),
                "end_date": r.end_date.isoformat(),
                "systems": [g.value for g in r.gnss_systems],
                "sampling_seconds": r.sampling_interval_s,
            },
            "workspace": {
                "application_root": self.workspace.app_root,
                "execution_root": self.workspace.bernese_root,
                "path_mapping_status": "confirmed" if self.workspace.bernese_root else "not_confirmed",
            },
            "inventory": [f.to_t41() for f in self.inventory.files if f.file_type_id],
            "validation": {
                "summary": "passed" if not self.validation.findings and not self.validation.checks_not_completed
                else "has_findings",
                "blocking_findings": [f.message for f in self.validation.blocking],
                "checks": [
                    {"rule_id": f.rule_id, "result": f.result.value, "severity": f.severity.value,
                     "affected": f.affected}
                    for f in self.validation.findings if f.rule_id
                ],
                "checks_not_completed": list(self.validation.checks_not_completed),
                "can_generate_configuration": self.validation.can_continue,
            },
        }


class CampaignPackage(_Model):
    """B6 output: Campaign tree and generated config files."""

    task_id: str
    campaign_relative_path: Optional[RelativePath] = None
    configuration_inventory: list[FileRecord] = Field(default_factory=list)
    configuration_checks: list[Finding] = Field(default_factory=list)
    ready_for_handoff: bool = False
    blocking_findings: list[Finding] = Field(default_factory=list)
    overwrite_confirmed: bool = Field(
        default=False,
        description="FREQ_04: existing files are never overwritten without "
        "user confirmation.",
    )

    @model_validator(mode="after")
    def _ready(self) -> "CampaignPackage":
        if self.ready_for_handoff and self.blocking_findings:
            raise ValueError("cannot be ready_for_handoff with blocking findings")
        if self.ready_for_handoff and not self.campaign_relative_path:
            raise ValueError("ready_for_handoff needs campaign_relative_path")
        return self


# --------------------------------------------------------------------------- #
# B2 <-> B7   JobStatus
# --------------------------------------------------------------------------- #


class JobStatus(_Model):
    task_id: str
    state: JobState = JobState.NOT_STARTED
    current_bpe_step: Optional[str] = None
    log_excerpt: str = Field(default="", max_length=4000)
    attempts: int = Field(default=0, ge=0, description="Retries used (FREQ_10).")
    updated_at: datetime = Field(default_factory=_utcnow)
    fallback_zip: Optional[RelativePath] = Field(
        default=None, description="export/ ZIP when Bernese cannot be run (UREQ_05)."
    )


# --------------------------------------------------------------------------- #
# B2 <-> B3   Explanation (RAG)
# --------------------------------------------------------------------------- #


class Citation(_Model):
    document: str = Field(description="Source document (e.g. Bernese 5.4 manual).")
    version: str = Field(description="Document version stored with the chunk (TREQ_02).")
    section: Optional[str] = None
    program_or_panel: Optional[str] = Field(default=None, examples=["GPSEST"])


class Explanation(_Model):
    """B3 answer to 'explain this finding / BPE error'."""

    task_id: str
    about: str = Field(description="finding_id or BPE step the text explains.")
    text: str
    citations: list[Citation] = Field(default_factory=list)
    documentation_covers_question: bool = Field(
        description="False when retrieval found nothing relevant; the text must "
        "then say so (FREQ_06)."
    )
    origin: Literal[FindingOrigin.AI_SUGGESTION] = FindingOrigin.AI_SUGGESTION

    @model_validator(mode="after")
    def _cited(self) -> "Explanation":
        if self.documentation_covers_question and not self.citations:
            raise ValueError("an answer claiming documentation coverage needs citations")
        return self


# --------------------------------------------------------------------------- #
# B2   Typed errors and the task record
# --------------------------------------------------------------------------- #


class ModuleError(_Model):
    code: ErrorCode
    module: Module
    message: str
    step: Optional[str] = Field(default=None, description="Step to re-run from.")
    retryable: bool = True
    log_excerpt: Optional[str] = Field(default=None, max_length=4000)


# Allowed task-state transitions. FAILED keeps the log and can be re-entered at
# the failed step (FREQ_10: retry the affected steps, not from scratch).
_NEXT: dict[TaskState, set[TaskState]] = {
    TaskState.DRAFT: {TaskState.CONFIRMED, TaskState.FAILED},
    TaskState.CONFIRMED: {TaskState.PREPARED, TaskState.DRAFT, TaskState.FAILED},
    TaskState.PREPARED: {TaskState.VALIDATED, TaskState.CONFIRMED, TaskState.FAILED},
    TaskState.VALIDATED: {TaskState.GENERATED, TaskState.PREPARED, TaskState.FAILED},
    TaskState.GENERATED: {TaskState.RUNNING, TaskState.VALIDATED, TaskState.FAILED},
    TaskState.RUNNING: {TaskState.DONE, TaskState.FAILED},
    TaskState.DONE: set(),
    TaskState.FAILED: {
        TaskState.DRAFT,
        TaskState.CONFIRMED,
        TaskState.PREPARED,
        TaskState.VALIDATED,
        TaskState.GENERATED,
    },
}

TRANSITIONS: dict[TaskState, frozenset[TaskState]] = {
    k: frozenset(v) for k, v in _NEXT.items()
}


def can_transition(src: TaskState, dst: TaskState) -> bool:
    return dst in TRANSITIONS[src]


class StateChange(_Model):
    at: datetime = Field(default_factory=_utcnow)
    from_state: Optional[TaskState]
    to_state: TaskState
    reason: str = ""


class TaskRecord(_Model):
    """Everything B2 stores per task in the App DB (TREQ_03)."""

    task_id: str
    user_id: str = Field(description="Per-user separation of files (TREQ_04).")
    state: TaskState = TaskState.DRAFT
    failed_step: Optional[TaskState] = Field(
        default=None, description="State to resume from when state == FAILED."
    )
    request_draft: ProcessingRequestDraft = Field(default_factory=ProcessingRequestDraft)
    request: Optional[ProcessingRequest] = None
    inventory: Optional[FileInventory] = None
    validation: Optional[ValidationReport] = None
    package: Optional[CampaignPackage] = None
    job: Optional[JobStatus] = None
    error: Optional[ModuleError] = None
    history: list[StateChange] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=_utcnow)

    def move_to(self, new: TaskState, reason: str = "") -> None:
        """Change state, enforcing the transition table."""
        if not can_transition(self.state, new):
            raise ValueError(f"illegal transition {self.state.value} -> {new.value}")
        if self.state is TaskState.FAILED:
            if self.failed_step is None or new is not self.failed_step:
                raise ValueError(
                    f"FAILED task must resume at {self.failed_step}, not {new}"
                )
        self.failed_step = self.state if new is TaskState.FAILED else None
        self.history.append(StateChange(from_state=self.state, to_state=new, reason=reason))
        self.state = new
