from dataclasses import dataclass

from .models import RankedCandidate, RankRequest, ScoreTrace


@dataclass(frozen=True)
class CandidateResult:
    candidate_id: str
    eligible: bool
    score: float
    hard_violations: int
    trace: ScoreTrace


def rank_candidates(request: RankRequest) -> list[RankedCandidate]:
    weights = request.weights
    total_weight = (
        weights.rule_compliance + weights.budget_fit + weights.functionality + weights.sustainability
    )
    results: list[CandidateResult] = []

    for candidate in request.candidates:
        trace = ScoreTrace(
            rule_compliance=round(candidate.rule_compliance * weights.rule_compliance / total_weight, 6),
            budget_fit=round(candidate.budget_fit * weights.budget_fit / total_weight, 6),
            functionality=round(candidate.functionality * weights.functionality / total_weight, 6),
            sustainability=round(candidate.sustainability * weights.sustainability / total_weight, 6),
        )
        eligible = candidate.hard_violations == 0
        score = round(
            sum((trace.rule_compliance, trace.budget_fit, trace.functionality, trace.sustainability)),
            6,
        )
        results.append(
            CandidateResult(
                candidate_id=candidate.candidate_id,
                eligible=eligible,
                score=score if eligible else 0.0,
                hard_violations=candidate.hard_violations,
                trace=trace,
            )
        )

    ordered = sorted(results, key=lambda item: (not item.eligible, -item.score, item.candidate_id))
    return [
        RankedCandidate(
            candidate_id=item.candidate_id,
            rank=index,
            eligible=item.eligible,
            score=item.score,
            hard_violations=item.hard_violations,
            trace=item.trace,
        )
        for index, item in enumerate(ordered, start=1)
    ]
