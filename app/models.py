from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


SourceType = Literal[
    "official_site",
    "government",
    "university",
    "foundation",
    "news",
    "registry",
]

PosterType = Literal[
    "official_provider",
    "known_agency_or_aggregator",
    "unknown_account_or_site",
]


class CheckRequest(BaseModel):
    input_type: Literal["url", "text", "screenshot"]
    content: str
    lang: Literal["auto", "th", "en"] = "auto"


class FetchResult(BaseModel):
    success: bool
    raw_text: str = ""
    page_title: str | None = None
    domain: str | None = None
    final_url: str | None = None
    social_handle: str | None = None
    login_wall: bool = False
    error: str | None = None
    ocr_engine: str | None = None


class ExtractedScholarship(BaseModel):
    name: str
    provider: str
    poster_name: str
    poster_domain: str | None = None
    poster_handle: str | None = None
    deadline: str
    amount: str
    eligibility: str
    how_to_apply: str
    fees: str
    detected_lang: Literal["th", "en"] = "en"
    observation_flags: list[str] = Field(default_factory=list)
    urls_mentioned: list[str] = Field(default_factory=list)
    # Domains the post sends applicants to (not the poster's own page, not news/reference links).
    apply_domains: list[str] = Field(default_factory=list)


class PosterIdentity(BaseModel):
    name: str
    domain_or_account: str
    age_info: str
    poster_type: PosterType
    poster_type_label: str
    reputation_status: str


class SourceComparisonRow(BaseModel):
    field: str
    post_says: str
    official_says: str


class TrackRecordItem(BaseModel):
    title: str
    url: str
    source_type: SourceType
    source_type_label: str
    snippet: str = ""


class OfficialSourceResult(BaseModel):
    found: bool
    url: str | None = None
    title: str | None = None
    source_type: SourceType | None = None
    comparison_rows: list[SourceComparisonRow] = Field(default_factory=list)
    note: str = ""
    # True: every apply link sits on the official provider's domain(s).
    # False: at least one apply link points somewhere else. None: nothing to compare.
    apply_channel_matches: bool | None = None
    official_domains: list[str] = Field(default_factory=list)


OverallStatus = Literal["evidence_found", "not_enough_evidence", "warning_signs"]


class ReportHeader(BaseModel):
    scholarship_name: str
    poster_display: str
    input_checked: str
    date_checked: str
    independent_sources_count: int
    coverage_text: str
    overall_status: OverallStatus
    overall_status_label: str
    overall_status_reason: str


class SectionE(BaseModel):
    official_links: list[dict[str, str]] = Field(default_factory=list)
    aoc_1441: dict[str, str] = Field(default_factory=dict)
    guidance: list[str] = Field(default_factory=list)


ParentAnswer = Literal["yes", "no", "unsure"]
ParentOutcome = Literal["stop_transfer", "warning_signs", "not_enough_evidence"]


class ParentCheckRequest(BaseModel):
    story: str
    answers: dict[str, ParentAnswer] = Field(default_factory=dict)
    lang: Literal["auto", "th", "en"] = "auto"


class ParentChecklistItem(BaseModel):
    id: str
    question: str
    weight: Literal["high", "medium"]
    answer: ParentAnswer | None = None


class ParentStoryFacts(BaseModel):
    scholarship_name: str
    provider: str
    amount: str
    mentions_scholarship: bool
    requested_actions: list[str] = Field(default_factory=list)
    requested_action_labels: list[str] = Field(default_factory=list)


class ParentReport(BaseModel):
    report_lang: Literal["th", "en"]
    outcome: ParentOutcome
    outcome_label: str
    outcome_reason: str
    reasons: list[str] = Field(default_factory=list)
    facts: ParentStoryFacts
    checklist: list[ParentChecklistItem] = Field(default_factory=list)
    official_found: bool = False
    official_url: str | None = None
    official_note: str = ""
    next_steps: list[str] = Field(default_factory=list)
    hotlines: list[dict[str, str]] = Field(default_factory=list)
    date_checked: str
    footer_disclaimer: str


class EvidenceReport(BaseModel):
    report_lang: Literal["th", "en"]
    header: ReportHeader
    section_a: PosterIdentity
    section_b: OfficialSourceResult
    section_c: list[TrackRecordItem] = Field(default_factory=list)
    section_d: list[str] = Field(default_factory=list)
    section_e: SectionE
    footer_disclaimer: str
    extraction_summary: ExtractedScholarship
