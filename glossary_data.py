"""
glossary_data.py
================

Plain-language medical glossary for low-literacy users.

Each entry maps a medical term to a simple bilingual explanation, e.g.
"Preeclampsia → High blood pressure during pregnancy".
"""

from __future__ import annotations

from typing import Dict, List

GLOSSARY: List[Dict[str, object]] = [
    {
        "term": {"en": "Preeclampsia", "bn": "প্রি-এক্লাম্পসিয়া"},
        "icon": "🩺",
        "meaning": {
            "en": "High blood pressure during pregnancy, often with swelling. "
            "It can be dangerous and needs a doctor.",
            "bn": "গর্ভাবস্থায় উচ্চ রক্তচাপ, প্রায়ই শরীর ফুলে যায়। এটি বিপজ্জনক "
            "হতে পারে এবং ডাক্তার দেখানো দরকার।",
        },
    },
    {
        "term": {"en": "Anaemia", "bn": "রক্তস্বল্পতা"},
        "icon": "🩸",
        "meaning": {
            "en": "Low iron / not enough healthy blood, which makes you tired "
            "and weak. Iron-rich food and tablets help.",
            "bn": "আয়রন কম / যথেষ্ট সুস্থ রক্ত নেই, যা ক্লান্ত ও দুর্বল করে। "
            "আয়রন সমৃদ্ধ খাবার ও ট্যাবলেট সাহায্য করে।",
        },
    },
    {
        "term": {"en": "Gestational diabetes", "bn": "গর্ভকালীন ডায়াবেটিস"},
        "icon": "🍬",
        "meaning": {
            "en": "High blood sugar that starts during pregnancy. Eating less "
            "sugar and check-ups keep it under control.",
            "bn": "গর্ভাবস্থায় শুরু হওয়া উচ্চ রক্তের সুগার। কম চিনি খাওয়া ও "
            "চেক-আপ এটি নিয়ন্ত্রণে রাখে।",
        },
    },
    {
        "term": {"en": "Antenatal care (ANC)", "bn": "গর্ভকালীন সেবা (ANC)"},
        "icon": "📅",
        "meaning": {
            "en": "The regular health check-ups during pregnancy to keep mother "
            "and baby safe.",
            "bn": "গর্ভাবস্থায় মা ও শিশুকে নিরাপদ রাখতে নিয়মিত স্বাস্থ্য চেক-আপ।",
        },
    },
    {
        "term": {"en": "Trimester", "bn": "ত্রৈমাসিক"},
        "icon": "🗓️",
        "meaning": {
            "en": "One of the three 3-month stages of pregnancy (first, second, "
            "third).",
            "bn": "গর্ভাবস্থার তিনটি ৩-মাসের ধাপের একটি (প্রথম, দ্বিতীয়, তৃতীয়)।",
        },
    },
    {
        "term": {"en": "Fetal movement", "bn": "ভ্রূণের নড়াচড়া"},
        "icon": "👣",
        "meaning": {
            "en": "The baby's kicks and movements you feel. Fewer movements can "
            "be a warning sign.",
            "bn": "শিশুর লাথি ও নড়াচড়া যা আপনি অনুভব করেন। কম নড়াচড়া বিপদের "
            "চিহ্ন হতে পারে।",
        },
    },
    {
        "term": {"en": "Postpartum", "bn": "প্রসব-পরবর্তী"},
        "icon": "🤱",
        "meaning": {
            "en": "The period after giving birth, when the mother's body heals "
            "and recovers.",
            "bn": "সন্তান জন্মের পরের সময়, যখন মায়ের শরীর সুস্থ হয়ে ওঠে।",
        },
    },
    {
        "term": {"en": "Exclusive breastfeeding", "bn": "শুধু বুকের দুধ খাওয়ানো"},
        "icon": "🍼",
        "meaning": {
            "en": "Giving the baby only breast milk — no water or other food — "
            "for the first 6 months.",
            "bn": "প্রথম ৬ মাস শিশুকে শুধু বুকের দুধ দেওয়া — পানি বা অন্য খাবার নয়।",
        },
    },
    {
        "term": {"en": "EPI (vaccination)", "bn": "ইপিআই (টিকা)"},
        "icon": "💉",
        "meaning": {
            "en": "The national programme of free vaccines that protect babies "
            "from serious diseases.",
            "bn": "শিশুদের গুরুতর রোগ থেকে রক্ষা করতে বিনামূল্যে টিকার জাতীয় কর্মসূচি।",
        },
    },
    {
        "term": {"en": "Haemorrhage", "bn": "রক্তক্ষরণ"},
        "icon": "🚨",
        "meaning": {
            "en": "Heavy bleeding. During or after pregnancy it is an emergency "
            "— go to a hospital at once.",
            "bn": "অতিরিক্ত রক্তপাত। গর্ভকালীন বা প্রসবের পর এটি জরুরি — অবিলম্বে "
            "হাসপাতালে যান।",
        },
    },
]
