"""
timeline_data.py
================

Pregnancy timeline knowledge for Mago Timeline.

Rather than store 40 individual weeks, we store curated *milestone* entries and
resolve any requested week to the nearest milestone at or before it. Each entry
is fully bilingual (English / বাংলা).

Public API:
    * ``trimester_for_week(week)`` -> 1 | 2 | 3
    * ``get_timeline_entry(week)`` -> dict with baby/mother/advice/nutrition
"""

from __future__ import annotations

from typing import Dict, List


# Ordered milestone entries. ``week`` is the first week the entry applies to.
_MILESTONES: List[Dict[str, object]] = [
    {
        "week": 4,
        "baby": {
            "en": "Tiny embryo the size of a poppy seed; the heart is beginning "
            "to form.",
            "bn": "পপি বীজের আকারের ক্ষুদ্র ভ্রূণ; হৃদপিণ্ড গঠন শুরু হচ্ছে।",
        },
        "mother": {
            "en": "You may have just missed your period. Mild tiredness and "
            "tender breasts are common.",
            "bn": "আপনার মাসিক বন্ধ হয়েছে। হালকা ক্লান্তি ও স্তনে ব্যথা স্বাভাবিক।",
        },
        "advice": {
            "en": "Start folic acid if you have not already, and avoid smoking, "
            "alcohol and unprescribed medicine.",
            "bn": "এখনো না নিলে ফলিক অ্যাসিড শুরু করুন এবং ধূমপান, মদ ও বিনা "
            "পরামর্শে ওষুধ এড়িয়ে চলুন।",
        },
        "nutrition": {
            "en": "Eat folate-rich greens and lentils.",
            "bn": "ফোলেট সমৃদ্ধ শাক ও ডাল খান।",
        },
    },
    {
        "week": 8,
        "baby": {
            "en": "About the size of a raspberry. Arms, legs and major organs "
            "are forming.",
            "bn": "প্রায় রাস্পবেরির আকার। হাত, পা ও প্রধান অঙ্গ গঠিত হচ্ছে।",
        },
        "mother": {
            "en": "Morning sickness and food aversions may peak. Eat small, "
            "frequent meals.",
            "bn": "সকালের বমিভাব ও খাবারে অরুচি বাড়তে পারে। অল্প অল্প করে বারবার খান।",
        },
        "advice": {
            "en": "Book your first antenatal check-up and confirm the pregnancy.",
            "bn": "প্রথম গর্ভকালীন চেক-আপ বুক করুন ও গর্ভাবস্থা নিশ্চিত করুন।",
        },
        "nutrition": {
            "en": "Ginger and dry foods can ease nausea.",
            "bn": "আদা ও শুকনো খাবার বমিভাব কমাতে পারে।",
        },
    },
    {
        "week": 12,
        "baby": {
            "en": "Size of a lime; fingers, toes and reflexes are developing.",
            "bn": "লেবুর আকার; আঙুল ও প্রতিক্রিয়া তৈরি হচ্ছে।",
        },
        "mother": {
            "en": "End of the first trimester — nausea often eases and energy "
            "returns.",
            "bn": "প্রথম ত্রৈমাসিকের শেষ — বমিভাব কমে ও শক্তি ফিরে আসে।",
        },
        "advice": {
            "en": "Attend your first formal check-up; iron and calcium may be "
            "advised.",
            "bn": "প্রথম আনুষ্ঠানিক চেক-আপে যান; আয়রন ও ক্যালসিয়াম পরামর্শ দেওয়া হতে পারে।",
        },
        "nutrition": {
            "en": "Add an extra small protein meal each day.",
            "bn": "প্রতিদিন একটি অতিরিক্ত ছোট প্রোটিন খাবার যোগ করুন।",
        },
    },
    {
        "week": 16,
        "baby": {
            "en": "Size of an avocado; the baby can make facial expressions.",
            "bn": "অ্যাভোকাডোর আকার; শিশু মুখের ভঙ্গি করতে পারে।",
        },
        "mother": {
            "en": "You may start to show. Some mothers feel the first flutters "
            "of movement.",
            "bn": "পেট দেখা যেতে পারে। কেউ কেউ প্রথম নড়াচড়া অনুভব করেন।",
        },
        "advice": {
            "en": "Keep taking iron-folic acid. Stay active with gentle walking.",
            "bn": "আয়রন-ফলিক অ্যাসিড নিতে থাকুন। হালকা হাঁটাচলায় সক্রিয় থাকুন।",
        },
        "nutrition": {
            "en": "Include calcium-rich milk and small fish.",
            "bn": "ক্যালসিয়াম সমৃদ্ধ দুধ ও ছোট মাছ রাখুন।",
        },
    },
    {
        "week": 20,
        "baby": {
            "en": "Halfway! Size of a banana; you may learn the baby's sex on a "
            "scan.",
            "bn": "অর্ধেক পথ! কলার আকার; স্ক্যানে শিশুর লিঙ্গ জানা যেতে পারে।",
        },
        "mother": {
            "en": "Movements become clearer. A growing belly may cause mild back "
            "ache.",
            "bn": "নড়াচড়া স্পষ্ট হয়। বাড়ন্ত পেটে হালকা পিঠে ব্যথা হতে পারে।",
        },
        "advice": {
            "en": "Have your mid-pregnancy ultrasound if available.",
            "bn": "সম্ভব হলে মাঝ-গর্ভাবস্থার আল্ট্রাসাউন্ড করান।",
        },
        "nutrition": {
            "en": "Drink plenty of safe water and eat fibre to prevent "
            "constipation.",
            "bn": "প্রচুর নিরাপদ পানি পান করুন ও কোষ্ঠকাঠিন্য এড়াতে আঁশযুক্ত খাবার খান।",
        },
    },
    {
        "week": 24,
        "baby": {
            "en": "Size of a corn cob; lungs are developing and the baby "
            "responds to sound.",
            "bn": "ভুট্টার আকার; ফুসফুস তৈরি হচ্ছে ও শিশু শব্দে সাড়া দেয়।",
        },
        "mother": {
            "en": "Belly grows faster. Watch for swelling and unusual headaches.",
            "bn": "পেট দ্রুত বাড়ে। ফোলা ও অস্বাভাবিক মাথাব্যথার দিকে খেয়াল রাখুন।",
        },
        "advice": {
            "en": "Your health worker may screen for gestational diabetes now.",
            "bn": "স্বাস্থ্যকর্মী এখন গর্ভকালীন ডায়াবেটিস পরীক্ষা করতে পারেন।",
        },
        "nutrition": {
            "en": "Limit sweets; choose fruit over sugary drinks.",
            "bn": "মিষ্টি সীমিত করুন; চিনিযুক্ত পানীয়ের বদলে ফল বেছে নিন।",
        },
    },
    {
        "week": 28,
        "baby": {
            "en": "Start of the third trimester; the baby can open its eyes and "
            "is the size of an eggplant.",
            "bn": "তৃতীয় ত্রৈমাসিকের শুরু; শিশু চোখ খুলতে পারে, বেগুনের আকার।",
        },
        "mother": {
            "en": "More frequent check-ups begin. Count the baby's daily "
            "movements.",
            "bn": "ঘন ঘন চেক-আপ শুরু হয়। শিশুর প্রতিদিনের নড়াচড়া গুনুন।",
        },
        "advice": {
            "en": "Learn the danger signs and plan where you will deliver.",
            "bn": "বিপদ চিহ্ন শিখুন এবং কোথায় প্রসব করবেন তা ঠিক করুন।",
        },
        "nutrition": {
            "en": "Keep protein and iron high to support blood and growth.",
            "bn": "রক্ত ও বৃদ্ধির জন্য প্রোটিন ও আয়রন বেশি রাখুন।",
        },
    },
    {
        "week": 32,
        "baby": {
            "en": "Size of a squash; gaining weight quickly and often head-down.",
            "bn": "স্কোয়াশের আকার; দ্রুত ওজন বাড়ছে ও প্রায়ই মাথা নিচের দিকে।",
        },
        "mother": {
            "en": "Shortness of breath and trouble sleeping are common. Rest on "
            "your left side.",
            "bn": "শ্বাসকষ্ট ও ঘুমে সমস্যা স্বাভাবিক। বাঁ কাত হয়ে বিশ্রাম নিন।",
        },
        "advice": {
            "en": "Prepare a birth plan and a bag for the facility.",
            "bn": "প্রসব পরিকল্পনা ও কেন্দ্রের জন্য একটি ব্যাগ প্রস্তুত করুন।",
        },
        "nutrition": {
            "en": "Smaller, more frequent meals ease heartburn.",
            "bn": "ছোট, ঘন ঘন খাবার বুক জ্বালা কমায়।",
        },
    },
    {
        "week": 36,
        "baby": {
            "en": "Size of a honeydew; lungs nearly mature and moving lower in "
            "the pelvis.",
            "bn": "হানিডিউয়ের আকার; ফুসফুস প্রায় পরিণত ও পেলভিসে নিচে নামছে।",
        },
        "mother": {
            "en": "You may feel pressure low down. Weekly check-ups are advised.",
            "bn": "তলপেটে চাপ অনুভব করতে পারেন। সাপ্তাহিক চেক-আপ পরামর্শ দেওয়া হয়।",
        },
        "advice": {
            "en": "Keep transport and emergency contacts ready for labour.",
            "bn": "প্রসবের জন্য যাতায়াত ও জরুরি যোগাযোগ প্রস্তুত রাখুন।",
        },
        "nutrition": {
            "en": "Stay well hydrated and keep eating iron-rich foods.",
            "bn": "ভালোভাবে পানি পান করুন ও আয়রন সমৃদ্ধ খাবার চালিয়ে যান।",
        },
    },
    {
        "week": 40,
        "baby": {
            "en": "Full term! The baby is ready to be born, around the size of a "
            "small pumpkin.",
            "bn": "পূর্ণ মেয়াদ! শিশু জন্মের জন্য প্রস্তুত, ছোট কুমড়ার মতো আকার।",
        },
        "mother": {
            "en": "Watch for regular contractions, water breaking or any "
            "bleeding.",
            "bn": "নিয়মিত ব্যথা, পানি ভাঙা বা রক্তপাতের দিকে খেয়াল রাখুন।",
        },
        "advice": {
            "en": "Go to your facility when labour starts. Do not delay if you "
            "see any danger sign.",
            "bn": "প্রসব শুরু হলে কেন্দ্রে যান। বিপদ চিহ্ন দেখলে দেরি করবেন না।",
        },
        "nutrition": {
            "en": "Eat light, energising foods and rest between contractions.",
            "bn": "হালকা, শক্তিদায়ক খাবার খান ও ব্যথার ফাঁকে বিশ্রাম নিন।",
        },
    },
]


def trimester_for_week(week: int) -> int:
    """Return the trimester (1, 2 or 3) for a given pregnancy week."""
    if week <= 13:
        return 1
    if week <= 27:
        return 2
    return 3


def get_timeline_entry(week: int) -> Dict[str, object]:
    """Resolve a pregnancy week to its nearest milestone entry.

    Args:
        week: Pregnancy week (1–42). Values are clamped to this range.

    Returns:
        A dict with ``week``, ``trimester`` and the bilingual ``baby``,
        ``mother``, ``advice`` and ``nutrition`` fields.
    """
    week = max(1, min(int(week), 42))
    chosen = _MILESTONES[0]
    for entry in _MILESTONES:
        if entry["week"] <= week:
            chosen = entry
        else:
            break

    return {
        "week": week,
        "trimester": trimester_for_week(week),
        "milestone_week": chosen["week"],
        "baby": chosen["baby"],
        "mother": chosen["mother"],
        "advice": chosen["advice"],
        "nutrition": chosen["nutrition"],
    }
