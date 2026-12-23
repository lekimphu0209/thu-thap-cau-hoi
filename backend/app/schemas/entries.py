import re
import uuid
from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, field_validator

from app.core.labels import canonical_label, clean_text

MAX_SCOPE_ITEMS = 10
MAX_SCOPE_LABEL_LENGTH = 100
MAX_TOPIC_LENGTH = 500
MAX_ANNOTATOR_NAME_LENGTH = 255


def _word_count(value: str) -> int:
    return len(re.findall(r"\S+", value))


def _normalize_scope_labels(values: list[str]) -> list[str]:
    seen: set[str] = set()
    labels: list[str] = []
    for value in values:
        label = canonical_label(value)
        key = label.casefold()
        if not label or key in seen:
            continue
        if len(label) > MAX_SCOPE_LABEL_LENGTH:
            raise ValueError(f"mỗi mục tối đa {MAX_SCOPE_LABEL_LENGTH} ký tự")
        seen.add(key)
        labels.append(label)
    if len(labels) > MAX_SCOPE_ITEMS:
        raise ValueError(f"tối đa {MAX_SCOPE_ITEMS} mục")
    return labels


ScopeLabels = Annotated[list[str], AfterValidator(_normalize_scope_labels)]


class EntryInput(BaseModel):
    @field_validator("*", mode="before")
    @classmethod
    def _clean_text(cls, value: object) -> object:
        return clean_text(value) if isinstance(value, str) else value


class CitationTextIn(EntryInput):
    content: str


class CitationTextOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    citation_text_id: int
    citation_id: int
    content: str
    order_index: int


class CitationIn(EntryInput):
    citation_type: str
    guideline_document_id: int
    guideline_section_id: int
    texts: list[CitationTextIn] = Field(default_factory=list, min_length=1)

    @field_validator("citation_type")
    @classmethod
    def _validate_citation_type(cls, value: str) -> str:
        if value not in ("REQUIRED", "SUPPORTING"):
            raise ValueError("citation_type phải là REQUIRED hoặc SUPPORTING")
        return value


class CitationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    citation_id: int
    citation_type: str
    guideline_document_id: int = Field(validation_alias='doc_id')
    guideline_section_id: int = Field(validation_alias='section_id')
    document_title: str | None
    section_path: str | None
    texts: list[CitationTextOut]
    order_index: int


class RequiredAnswerPointIn(EntryInput):
    content: str = Field(min_length=1)


class RequiredAnswerPointOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    answer_point_id: int
    content: str
    order_index: int


class QaEntryUpsertRequest(EntryInput):
    subgroup_id: int
    role: str
    disease_or_topic: str = Field(max_length=MAX_TOPIC_LENGTH)
    related_specialties: ScopeLabels = Field(default_factory=list)
    query: str = Field(min_length=1)
    expected_behavior: str = Field(min_length=1)
    evidence: str
    finding: str
    impression: str
    conclusion: str
    required_answer_points: list[RequiredAnswerPointIn] = Field(default_factory=list)
    safety_notes: str | None = None
    annotator_name: str = Field(max_length=MAX_ANNOTATOR_NAME_LENGTH)
    review_status: str = Field(default="draft", min_length=1)
    note_for_expert: str | None = None
    citations: list[CitationIn] = Field(default_factory=list)

    @field_validator("evidence", "finding", "impression", "conclusion")
    @classmethod
    def _validate_answer_field(cls, value: str) -> str:
        words = _word_count(value)
        if words < 20:
            raise ValueError("phải có ít nhất 20 từ")
        if words > 200:
            raise ValueError("không được vượt quá 200 từ")
        return value


class QaEntryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    entry_id: uuid.UUID
    doctor_id: int
    subgroup_id: int
    slot_index: int
    is_extra: bool
    role: str
    disease_or_topic: str
    related_specialties: list[str]
    query: str
    expected_behavior: str
    evidence: str
    finding: str
    impression: str
    conclusion: str
    required_answer_points: list[RequiredAnswerPointOut]
    safety_notes: str | None
    annotator_name: str
    review_status: str
    note_for_expert: str | None
    created_at: datetime
    updated_at: datetime
    citations: list[CitationOut]


class QaEntryCreateResult(BaseModel):
    entry: QaEntryResponse
    duplicate_warning: bool
