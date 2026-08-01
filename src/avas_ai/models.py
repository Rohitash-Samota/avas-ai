from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator


def to_camel(value: str) -> str:
    first, *rest = value.split("_")
    return first + "".join(part.capitalize() for part in rest)


class ApiModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid")


Identifier = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
UnitScore = Annotated[float, Field(ge=0, le=1)]


class RankingWeights(ApiModel):
    rule_compliance: UnitScore = 0.40
    budget_fit: UnitScore = 0.25
    functionality: UnitScore = 0.20
    sustainability: UnitScore = 0.15

    @model_validator(mode="after")
    def require_positive_total(self) -> "RankingWeights":
        if self.rule_compliance + self.budget_fit + self.functionality + self.sustainability <= 0:
            raise ValueError("At least one ranking weight must be greater than zero")
        return self


class CandidateInput(ApiModel):
    candidate_id: Identifier
    rule_compliance: UnitScore
    budget_fit: UnitScore
    functionality: UnitScore
    sustainability: UnitScore
    hard_violations: int = Field(default=0, ge=0, le=100)


class RankRequest(ApiModel):
    tenant_id: Identifier
    project_id: Identifier
    context_version: Identifier
    candidates: list[CandidateInput] = Field(min_length=1, max_length=50)
    weights: RankingWeights = Field(default_factory=RankingWeights)

    @model_validator(mode="after")
    def require_unique_candidates(self) -> "RankRequest":
        identifiers = [candidate.candidate_id for candidate in self.candidates]
        if len(identifiers) != len(set(identifiers)):
            raise ValueError("candidateId values must be unique")
        return self


class ScoreTrace(ApiModel):
    rule_compliance: float
    budget_fit: float
    functionality: float
    sustainability: float


class RankedCandidate(ApiModel):
    candidate_id: str
    rank: int
    eligible: bool
    score: float
    hard_violations: int
    trace: ScoreTrace


class RankResponse(ApiModel):
    request_id: str
    tenant_id: str
    project_id: str
    context_version: str
    algorithm_version: str
    candidates: list[RankedCandidate]
