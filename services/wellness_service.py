"""
services/wellness_service.py
============================

Small service powering Mago-AI's wellness features:

    * a random **daily health tip** (changes each refresh / each day),
    * a random **motivational message**,
    * **week-aware recommendations** (delegates to ``wellness_data``).

Selection is random per call so the home page feels fresh on every refresh,
with an optional deterministic "tip of the day" seeded by the date.
"""

from __future__ import annotations

import datetime as _dt
import random
from typing import Dict, List

import wellness_data


def random_tip() -> Dict[str, str]:
    """Return a random daily health tip (bilingual dict)."""
    return random.choice(wellness_data.HEALTH_TIPS)


def random_motivation() -> Dict[str, str]:
    """Return a random motivational message (bilingual dict)."""
    return random.choice(wellness_data.MOTIVATIONS)


def tip_of_the_day() -> Dict[str, str]:
    """Return a stable 'tip of the day' (same for the whole calendar day)."""
    seed = int(_dt.date.today().strftime("%Y%m%d"))
    rng = random.Random(seed)
    return rng.choice(wellness_data.HEALTH_TIPS)


def motivation_of_the_day() -> Dict[str, str]:
    """Return a stable motivational message for the whole calendar day."""
    seed = int(_dt.date.today().strftime("%Y%m%d")) + 7
    rng = random.Random(seed)
    return rng.choice(wellness_data.MOTIVATIONS)


def recommendations(week: int) -> List[Dict[str, str]]:
    """Return week-aware personalised recommendations."""
    return wellness_data.recommendations_for_week(week)
