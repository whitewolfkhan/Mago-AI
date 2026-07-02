"""
services/risk_engine.py
=======================

Rule-based maternal risk assessment engine for Mago RiskScan.

This is a transparent, deterministic clinical *decision support* tool — not a
diagnosis. Each input is scored against simple, well-known maternal warning
thresholds. The highest-severity rule that fires determines the overall level.

The thresholds are intentionally conservative and educational; the output
always nudges toward professional care for anything above low risk.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum
from typing import Dict, List

from utils.logger import get_logger

log = get_logger(__name__)


class RiskLevel(IntEnum):
    """Ordered maternal risk levels (higher = more serious)."""

    LOW = 0
    MODERATE = 1
    HIGH = 2


# Bilingual labels + colours for each level, keyed by enum value.
RISK_META: Dict[int, Dict[str, str]] = {
    RiskLevel.LOW: {
        "key": "risk.low",
        "emoji": "🟢",
        "color": "#2BB673",
    },
    RiskLevel.MODERATE: {
        "key": "risk.moderate",
        "emoji": "🟡",
        "color": "#F4A93C",
    },
    RiskLevel.HIGH: {
        "key": "risk.high",
        "emoji": "🔴",
        "color": "#E94F4F",
    },
}


@dataclass
class RiskInput:
    """User-supplied vitals for a risk assessment."""

    systolic: int
    diastolic: int
    glucose: float
    week: int
    weight_gain: float
    fetal_movements: int


@dataclass
class RiskResult:
    """Outcome of a risk assessment."""

    level: RiskLevel
    reasons: List[Dict[str, str]] = field(default_factory=list)
    action: Dict[str, str] = field(default_factory=dict)
    followup: Dict[str, str] = field(default_factory=dict)


# --------------------------------------------------------------------------- #
# Bilingual reason builders
# --------------------------------------------------------------------------- #
def _bi(en: str, bn: str) -> Dict[str, str]:
    """Create a bilingual {en, bn} fragment."""
    return {"en": en, "bn": bn}


def _evaluate_bp(inp: RiskInput) -> tuple[RiskLevel, Dict[str, str] | None]:
    """Score blood pressure against pre-eclampsia/hypertension thresholds."""
    sys_, dia = inp.systolic, inp.diastolic
    if sys_ >= 160 or dia >= 110:
        return RiskLevel.HIGH, _bi(
            f"Blood pressure {sys_}/{dia} is severely high (≥160/110), a sign of "
            "possible severe pre-eclampsia.",
            f"রক্তচাপ {sys_}/{dia} অত্যন্ত বেশি (≥১৬০/১১০), যা গুরুতর প্রি-এক্লাম্পসিয়ার "
            "লক্ষণ হতে পারে।",
        )
    if sys_ >= 140 or dia >= 90:
        return RiskLevel.MODERATE, _bi(
            f"Blood pressure {sys_}/{dia} is high (≥140/90) and needs monitoring.",
            f"রক্তচাপ {sys_}/{dia} বেশি (≥১৪০/৯০) এবং নজরে রাখা দরকার।",
        )
    if sys_ < 90 or dia < 60:
        return RiskLevel.MODERATE, _bi(
            f"Blood pressure {sys_}/{dia} is low, which can cause dizziness and "
            "weakness.",
            f"রক্তচাপ {sys_}/{dia} কম, যা মাথা ঘোরা ও দুর্বলতা ঘটাতে পারে।",
        )
    return RiskLevel.LOW, None


def _evaluate_glucose(inp: RiskInput) -> tuple[RiskLevel, Dict[str, str] | None]:
    """Score fasting blood glucose (mmol/L) for gestational diabetes."""
    g = inp.glucose
    if g >= 7.0:
        return RiskLevel.HIGH, _bi(
            f"Blood glucose {g:.1f} mmol/L is very high and suggests poorly "
            "controlled diabetes.",
            f"রক্তের সুগার {g:.1f} mmol/L অনেক বেশি, যা অনিয়ন্ত্রিত ডায়াবেটিস নির্দেশ করে।",
        )
    if g >= 5.3:
        return RiskLevel.MODERATE, _bi(
            f"Blood glucose {g:.1f} mmol/L is above the pregnancy fasting target "
            "(<5.3) and may indicate gestational diabetes.",
            f"রক্তের সুগার {g:.1f} mmol/L গর্ভকালীন খালি পেটের লক্ষ্যমাত্রার (<৫.৩) "
            "চেয়ে বেশি, যা গর্ভকালীন ডায়াবেটিস নির্দেশ করতে পারে।",
        )
    if g < 3.0:
        return RiskLevel.MODERATE, _bi(
            f"Blood glucose {g:.1f} mmol/L is low; eat something and recheck.",
            f"রক্তের সুগার {g:.1f} mmol/L কম; কিছু খেয়ে আবার মাপুন।",
        )
    return RiskLevel.LOW, None


def _evaluate_fetal(inp: RiskInput) -> tuple[RiskLevel, Dict[str, str] | None]:
    """Score fetal movement count (per 2 hours) after 28 weeks."""
    if inp.week < 28:
        return RiskLevel.LOW, None
    moves = inp.fetal_movements
    if moves <= 2:
        return RiskLevel.HIGH, _bi(
            f"Only {moves} fetal movements in 2 hours is too few after week 28 and "
            "needs urgent checking.",
            f"২ ঘণ্টায় মাত্র {moves} বার নড়াচড়া ২৮ সপ্তাহের পর খুব কম, জরুরি "
            "যাচাই প্রয়োজন।",
        )
    if moves < 6:
        return RiskLevel.MODERATE, _bi(
            f"{moves} movements in 2 hours is on the low side; rest, drink water "
            "and count again.",
            f"২ ঘণ্টায় {moves} বার নড়াচড়া কিছুটা কম; বিশ্রাম নিন, পানি পান করুন ও "
            "আবার গুনুন।",
        )
    return RiskLevel.LOW, None


def _evaluate_weight(inp: RiskInput) -> tuple[RiskLevel, Dict[str, str] | None]:
    """Score total weight gain very roughly against expected gain for the week."""
    if inp.week < 12:
        return RiskLevel.LOW, None
    # Rough expected gain: ~0.4 kg/week after the first trimester.
    expected = max(0.0, (inp.week - 12) * 0.4)
    gain = inp.weight_gain
    if gain > expected + 8:
        return RiskLevel.MODERATE, _bi(
            f"Weight gain of {gain:.1f} kg is much higher than expected (~"
            f"{expected:.0f} kg); sudden gain can signal fluid retention.",
            f"{gain:.1f} কেজি ওজন বৃদ্ধি প্রত্যাশার (~{expected:.0f} কেজি) চেয়ে অনেক "
            "বেশি; হঠাৎ বৃদ্ধি পানি জমার লক্ষণ হতে পারে।",
        )
    if inp.week > 20 and gain < 2:
        return RiskLevel.MODERATE, _bi(
            f"Weight gain of {gain:.1f} kg is very low for week {inp.week}; the "
            "baby may not be getting enough nutrition.",
            f"{inp.week} সপ্তাহে {gain:.1f} কেজি ওজন বৃদ্ধি খুব কম; শিশু যথেষ্ট পুষ্টি "
            "নাও পেতে পারে।",
        )
    return RiskLevel.LOW, None


# Recommended actions + follow-ups, keyed by final level.
_ACTIONS: Dict[int, Dict[str, str]] = {
    RiskLevel.LOW: _bi(
        "Everything looks reassuring. Keep up your routine antenatal check-ups "
        "and healthy habits.",
        "সবকিছু আশ্বস্তকর দেখাচ্ছে। নিয়মিত গর্ভকালীন চেক-আপ ও স্বাস্থ্যকর অভ্যাস "
        "চালিয়ে যান।",
    ),
    RiskLevel.MODERATE: _bi(
        "Please see a health worker or doctor within a day or two to review "
        "these findings. Watch closely for any danger signs.",
        "এই ফলাফল পর্যালোচনার জন্য এক-দুই দিনের মধ্যে স্বাস্থ্যকর্মী বা ডাক্তার দেখান। "
        "যেকোনো বিপদ চিহ্নের দিকে ভালোভাবে খেয়াল রাখুন।",
    ),
    RiskLevel.HIGH: _bi(
        "This needs urgent care. Go to the nearest hospital or health complex "
        "now, or call 999 for an ambulance.",
        "এর জন্য জরুরি সেবা প্রয়োজন। এখনই নিকটস্থ হাসপাতাল বা স্বাস্থ্য কমপ্লেক্সে যান, "
        "অথবা অ্যাম্বুলেন্সের জন্য ৯৯৯-এ কল করুন।",
    ),
}

_FOLLOWUPS: Dict[int, Dict[str, str]] = {
    RiskLevel.LOW: _bi(
        "Next routine check-up as scheduled.",
        "নির্ধারিত সময়ে পরবর্তী নিয়মিত চেক-আপ।",
    ),
    RiskLevel.MODERATE: _bi(
        "Re-check the abnormal value and book a clinic visit within 48 hours.",
        "অস্বাভাবিক মানটি আবার যাচাই করুন এবং ৪৮ ঘণ্টার মধ্যে ক্লিনিকে যান।",
    ),
    RiskLevel.HIGH: _bi(
        "Do not wait for the next appointment — seek emergency care immediately "
        "and arrange transport.",
        "পরবর্তী অ্যাপয়েন্টমেন্টের জন্য অপেক্ষা করবেন না — অবিলম্বে জরুরি সেবা নিন ও "
        "যাতায়াত ব্যবস্থা করুন।",
    ),
}


def assess_risk(inp: RiskInput) -> RiskResult:
    """Run all rules and return the combined maternal risk result.

    Args:
        inp: The user's vitals.

    Returns:
        A :class:`RiskResult` whose ``level`` is the worst rule that fired and
        whose ``reasons`` list explains every triggered rule.
    """
    evaluators = (
        _evaluate_bp,
        _evaluate_glucose,
        _evaluate_fetal,
        _evaluate_weight,
    )

    overall = RiskLevel.LOW
    reasons: List[Dict[str, str]] = []

    for evaluate in evaluators:
        level, reason = evaluate(inp)
        if reason is not None:
            reasons.append(reason)
        overall = RiskLevel(max(overall, level))

    if not reasons:
        reasons.append(
            _bi(
                "All entered values are within the normal range.",
                "প্রবেশ করা সব মান স্বাভাবিক সীমার মধ্যে আছে।",
            )
        )

    log.info("RiskScan -> level=%s reasons=%d", overall.name, len(reasons))

    return RiskResult(
        level=overall,
        reasons=reasons,
        action=_ACTIONS[overall],
        followup=_FOLLOWUPS[overall],
    )
