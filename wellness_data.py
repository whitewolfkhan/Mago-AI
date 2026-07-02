"""
wellness_data.py
================

Bilingual content + rules for Mago-AI's wellness features:

    * ``HEALTH_TIPS``        — short daily health tips (random on refresh).
    * ``MOTIVATIONS``        — gentle motivational / supportive messages.
    * ``recommendations_for_week(week)`` — week-aware personalised actions.

All user-facing strings carry ``en`` and ``bn`` variants. No model calls — this
is fast, offline knowledge so the features work even without an API key.
"""

from __future__ import annotations

from typing import Dict, List

# --------------------------------------------------------------------------- #
# Daily health tips (a random one is shown each refresh).
# --------------------------------------------------------------------------- #
HEALTH_TIPS: List[Dict[str, str]] = [
    {"en": "Drink plenty of clean (boiled or filtered) water today.",
     "bn": "আজ প্রচুর পরিমাণে পরিষ্কার (ফোটানো বা ফিল্টার করা) পানি পান করুন।"},
    {"en": "Take your iron and folic acid tablet with food, not with tea.",
     "bn": "আয়রন ও ফলিক অ্যাসিড ট্যাবলেট খাবারের সাথে নিন, চায়ের সাথে নয়।"},
    {"en": "Eat one extra egg or a handful of lentils for protein.",
     "bn": "প্রোটিনের জন্য একটি অতিরিক্ত ডিম বা এক মুঠো ডাল খান।"},
    {"en": "Rest on your left side — it helps blood reach your baby.",
     "bn": "বাঁ কাত হয়ে বিশ্রাম নিন — এতে শিশুর কাছে রক্ত ভালোভাবে পৌঁছায়।"},
    {"en": "Wash your hands before eating and before feeding your baby.",
     "bn": "খাওয়ার আগে ও শিশুকে খাওয়ানোর আগে হাত ধুয়ে নিন।"},
    {"en": "A short 15–20 minute walk keeps you and your baby healthy.",
     "bn": "১৫–২০ মিনিটের ছোট হাঁটা আপনাকে ও আপনার শিশুকে সুস্থ রাখে।"},
    {"en": "Eat colourful vegetables and a seasonal fruit every day.",
     "bn": "প্রতিদিন রঙিন শাকসবজি ও একটি মৌসুমি ফল খান।"},
    {"en": "Avoid heavy lifting and give yourself time to rest.",
     "bn": "ভারী জিনিস তোলা এড়িয়ে চলুন এবং নিজেকে বিশ্রামের সময় দিন।"},
    {"en": "Keep all your antenatal check-up appointments.",
     "bn": "আপনার সব গর্ভকালীন চেক-আপের সময়সূচি মেনে চলুন।"},
    {"en": "Limit tea, coffee and very salty or fried street food.",
     "bn": "চা, কফি এবং অতিরিক্ত লবণাক্ত বা ভাজা রাস্তার খাবার সীমিত করুন।"},
    {"en": "Add a glass of milk or some yogurt for calcium today.",
     "bn": "আজ ক্যালসিয়ামের জন্য এক গ্লাস দুধ বা কিছু দই যোগ করুন।"},
    {"en": "Sleep at least 8 hours and nap when you feel tired.",
     "bn": "অন্তত ৮ ঘণ্টা ঘুমান এবং ক্লান্ত লাগলে দিনে একটু বিশ্রাম নিন।"},
]


# --------------------------------------------------------------------------- #
# Gentle motivational / supportive messages.
# --------------------------------------------------------------------------- #
MOTIVATIONS: List[Dict[str, str]] = [
    {"en": "You are not alone. Caring for yourself is part of caring for your "
            "baby.",
     "bn": "আপনি একা নন। নিজের যত্ন নেওয়াও শিশুর যত্নের অংশ।"},
    {"en": "Every small step you take today helps your baby grow strong.",
     "bn": "আজ আপনার প্রতিটি ছোট পদক্ষেপ আপনার শিশুকে শক্তিশালী হতে সাহায্য করে।"},
    {"en": "You are doing wonderfully. Be kind and patient with yourself.",
     "bn": "আপনি দারুণ করছেন। নিজের প্রতি সদয় ও ধৈর্যশীল হোন।"},
    {"en": "Your body is doing something amazing. Trust it and rest when needed.",
     "bn": "আপনার শরীর অসাধারণ কিছু করছে। এতে আস্থা রাখুন ও প্রয়োজনে বিশ্রাম নিন।"},
    {"en": "It is okay to ask your family for help. You deserve support.",
     "bn": "পরিবারের কাছে সাহায্য চাওয়া ঠিক আছে। আপনি সহায়তা পাওয়ার যোগ্য।"},
    {"en": "One day at a time. You are stronger than you think.",
     "bn": "একটি করে দিন এগিয়ে চলুন। আপনি যতটা ভাবেন তার চেয়ে শক্তিশালী।"},
    {"en": "Your love and care already mean the world to your baby.",
     "bn": "আপনার ভালোবাসা ও যত্ন এখনই আপনার শিশুর কাছে সবকিছু।"},
    {"en": "Take a deep breath. You and your baby are going to be okay.",
     "bn": "একটি গভীর শ্বাস নিন। আপনি ও আপনার শিশু ভালো থাকবেন।"},
]


# --------------------------------------------------------------------------- #
# Week-aware personalised recommendations.
# Each rule covers a week range and offers 3 concrete actions.
# --------------------------------------------------------------------------- #
_RECOMMENDATION_RULES: List[Dict[str, object]] = [
    {
        "range": (1, 12),
        "actions": [
            {"icon": "💊", "en": "Take folic acid every day",
             "bn": "প্রতিদিন ফলিক অ্যাসিড নিন"},
            {"icon": "🍵", "en": "Eat small, frequent meals to ease nausea",
             "bn": "বমিভাব কমাতে অল্প অল্প করে বারবার খান"},
            {"icon": "🩺", "en": "Book your first antenatal check-up",
             "bn": "প্রথম গর্ভকালীন চেক-আপ বুক করুন"},
        ],
    },
    {
        "range": (13, 27),
        "actions": [
            {"icon": "🥚", "en": "Eat more protein (egg, fish, dal)",
             "bn": "বেশি প্রোটিন খান (ডিম, মাছ, ডাল)"},
            {"icon": "🚶‍♀️", "en": "Walk 20 minutes at an easy pace",
             "bn": "ধীরে ধীরে ২০ মিনিট হাঁটুন"},
            {"icon": "🥛", "en": "Add calcium — milk, yogurt or small fish",
             "bn": "ক্যালসিয়াম যোগ করুন — দুধ, দই বা ছোট মাছ"},
        ],
    },
    {
        "range": (28, 36),
        "actions": [
            {"icon": "🍳", "en": "Eat more protein for your baby's growth",
             "bn": "শিশুর বৃদ্ধির জন্য বেশি প্রোটিন খান"},
            {"icon": "🚶‍♀️", "en": "Walk 20 minutes daily if you feel well",
             "bn": "ভালো বোধ করলে প্রতিদিন ২০ মিনিট হাঁটুন"},
            {"icon": "👣", "en": "Count your baby's kicks every day",
             "bn": "প্রতিদিন শিশুর নড়াচড়া (লাথি) গুনুন"},
        ],
    },
    {
        "range": (37, 42),
        "actions": [
            {"icon": "👜", "en": "Keep your hospital bag and transport ready",
             "bn": "হাসপাতালের ব্যাগ ও যাতায়াত প্রস্তুত রাখুন"},
            {"icon": "👣", "en": "Count kicks and watch for labour signs",
             "bn": "নড়াচড়া গুনুন ও প্রসবের লক্ষণ খেয়াল রাখুন"},
            {"icon": "🍚", "en": "Eat light, energising meals and rest well",
             "bn": "হালকা, শক্তিদায়ক খাবার খান ও ভালো বিশ্রাম নিন"},
        ],
    },
]


def recommendations_for_week(week: int) -> List[Dict[str, str]]:
    """Return 3 personalised action recommendations for a pregnancy week.

    Args:
        week: Pregnancy week (1–42, clamped).

    Returns:
        A list of action dicts with ``icon``, ``en`` and ``bn`` keys.
    """
    week = max(1, min(int(week), 42))
    for rule in _RECOMMENDATION_RULES:
        lo, hi = rule["range"]  # type: ignore[misc]
        if lo <= week <= hi:
            return rule["actions"]  # type: ignore[return-value]
    return _RECOMMENDATION_RULES[-1]["actions"]  # type: ignore[return-value]
