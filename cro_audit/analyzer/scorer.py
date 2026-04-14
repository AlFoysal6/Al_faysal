from dataclasses import dataclass, field
from datetime import datetime

from config import CATEGORY_WEIGHTS, GRADE_COLORS, GRADE_THRESHOLDS, CATEGORY_ICONS


@dataclass
class ScoredCategory:
    key: str
    label: str
    icon: str
    final_score: int
    weight: float
    weighted_contribution: float
    issues: list = field(default_factory=list)
    positives: list = field(default_factory=list)
    recommendations: list = field(default_factory=list)
    ai_copy_example: str = None
    score_color: str = "#ffc107"


@dataclass
class AuditReport:
    url: str
    final_url: str
    overall_score: float
    letter_grade: str
    grade_color: str
    categories: list
    top_priority: str
    executive_summary: str
    ai_enhanced: bool
    generated_at: str
    load_time_ms: float


def _clamp(value: int, lo: int = 0, hi: int = 100) -> int:
    return max(lo, min(hi, value))


def _score_color(score: int) -> str:
    if score >= 75:
        return "#198754"
    if score >= 50:
        return "#ffc107"
    return "#dc3545"


def _letter_grade(score: float) -> str:
    for grade, threshold in sorted(GRADE_THRESHOLDS.items(), key=lambda x: -x[1]):
        if score >= threshold:
            return grade
    return "F"


def compute_final_score(rule_results: list, ai_meta: dict, page) -> AuditReport:
    """
    Merge rule scores with AI adjustments, apply weights, produce AuditReport.

    ai_meta structure expected:
    {
        "categories": {
            "<key>": {
                "ai_score_adjustment": int,
                "ai_issues": [...],
                "ai_recommendations": [...],
                "ai_copy_example": str | None,
            }
        },
        "top_priority_finding": str,
        "executive_summary": str,
        "ai_enhanced": bool,
    }
    """
    ai_categories = (ai_meta or {}).get("categories", {})
    ai_enhanced = (ai_meta or {}).get("ai_enhanced", False)

    scored: list[ScoredCategory] = []
    for result in rule_results:
        key = result.key
        weight = CATEGORY_WEIGHTS.get(key, 0.0)
        ai_data = ai_categories.get(key, {})

        adjustment = ai_data.get("ai_score_adjustment", 0)
        final_score = _clamp(result.rule_score + adjustment)

        all_issues = list(result.issues) + list(ai_data.get("ai_issues", []))
        all_recs = list(ai_data.get("ai_recommendations", []))

        scored.append(
            ScoredCategory(
                key=key,
                label=result.label,
                icon=CATEGORY_ICONS.get(key, "bi-circle"),
                final_score=final_score,
                weight=weight,
                weighted_contribution=round(final_score * weight, 2),
                issues=all_issues,
                positives=list(result.positives),
                recommendations=all_recs,
                ai_copy_example=ai_data.get("ai_copy_example"),
                score_color=_score_color(final_score),
            )
        )

    overall = round(sum(c.weighted_contribution for c in scored), 1)
    grade = _letter_grade(overall)

    return AuditReport(
        url=page.url,
        final_url=page.final_url or page.url,
        overall_score=overall,
        letter_grade=grade,
        grade_color=GRADE_COLORS.get(grade, "#6c757d"),
        categories=scored,
        top_priority=ai_meta.get("top_priority_finding", _fallback_top_priority(scored)),
        executive_summary=ai_meta.get("executive_summary", _fallback_summary(overall, grade)),
        ai_enhanced=ai_enhanced,
        generated_at=datetime.utcnow().strftime("%B %d, %Y at %H:%M UTC"),
        load_time_ms=page.load_time_ms,
    )


def _fallback_top_priority(scored: list) -> str:
    worst = sorted(scored, key=lambda c: c.weighted_contribution)
    for cat in worst:
        if cat.issues:
            return cat.issues[0]
    return "Review all category issues above and address the lowest-scoring areas first."


def _fallback_summary(score: float, grade: str) -> str:
    if grade == "A":
        return (
            f"This page scores {score:.0f}/100 — excellent CRO fundamentals in place. "
            "Focus on incremental A/B testing to push conversion rates higher."
        )
    if grade == "B":
        return (
            f"This page scores {score:.0f}/100 — solid foundations with room for improvement. "
            "Addressing the flagged issues could meaningfully lift conversion rates."
        )
    if grade == "C":
        return (
            f"This page scores {score:.0f}/100 — average performance with several conversion gaps. "
            "Prioritise the highest-weight failing categories for the biggest impact."
        )
    if grade == "D":
        return (
            f"This page scores {score:.0f}/100 — significant CRO problems present. "
            "Multiple foundational issues are likely costing substantial revenue. Immediate action recommended."
        )
    return (
        f"This page scores {score:.0f}/100 — critical conversion issues across multiple areas. "
        "A structured CRO overhaul is recommended before investing further in paid traffic."
    )
