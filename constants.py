"""
constants.py
============

Static, bilingual domain data for Mago-AI.

Everything here is offline knowledge: navigation items, the emergency referral
directory (division → district → hospital → upazila → phone), the pregnancy
week timeline, nutrition guidance, newborn care topics, the learn library and
the danger-sign checklist.

All user-facing text carries both ``en`` and ``bn`` variants so the UI stays
fully bilingual without any model calls. Phone numbers are dummy/illustrative.
"""

from __future__ import annotations

from typing import Dict, List, TypedDict


# --------------------------------------------------------------------------- #
# Typed helpers
# --------------------------------------------------------------------------- #
class Bilingual(TypedDict):
    en: str
    bn: str


# --------------------------------------------------------------------------- #
# Navigation registry — single source of truth for the sidebar + router.
# Each page id maps to an icon and an i18n key.
# --------------------------------------------------------------------------- #
NAV_ITEMS: List[Dict[str, str]] = [
    {"id": "home", "icon": "🏠", "key": "nav.home"},
    {"id": "voicecare", "icon": "🎙️", "key": "nav.voicecare"},
    {"id": "doctor", "icon": "🩺", "key": "nav.doctor"},
    {"id": "riskscan", "icon": "🚦", "key": "nav.riskscan"},
    {"id": "alert", "icon": "🚨", "key": "nav.alert"},
    {"id": "referral", "icon": "🏥", "key": "nav.referral"},
    {"id": "timeline", "icon": "📅", "key": "nav.timeline"},
    {"id": "nutrition", "icon": "🍎", "key": "nav.nutrition"},
    {"id": "babycare", "icon": "🤱", "key": "nav.babycare"},
    {"id": "learn", "icon": "📖", "key": "nav.learn"},
    {"id": "blood", "icon": "🩸", "key": "nav.blood"},
    {"id": "admin", "icon": "🛡️", "key": "admin.title"},
    {"id": "about", "icon": "❤️", "key": "nav.about"},
]


# --------------------------------------------------------------------------- #
# Home feature cards
# --------------------------------------------------------------------------- #
FEATURE_CARDS: List[Dict[str, object]] = [
    {
        "page": "voicecare",
        "icon": "🎙️",
        "title": {"en": "VoiceCare", "bn": "ভয়েসকেয়ার"},
        "desc": {
            "en": "Talk to Mago in Bangla and hear the answer back.",
            "bn": "বাংলায় মাগোর সাথে কথা বলুন, কণ্ঠে উত্তর শুনুন।",
        },
    },
    {
        "page": "doctor",
        "icon": "🩺",
        "title": {"en": "Doctor AI", "bn": "ডাক্তার AI"},
        "desc": {
            "en": "Empathetic answers on pregnancy & newborn care.",
            "bn": "গর্ভাবস্থা ও নবজাতক সেবায় সহানুভূতিশীল উত্তর।",
        },
    },
    {
        "page": "riskscan",
        "icon": "🚦",
        "title": {"en": "RiskScan", "bn": "ঝুঁকি যাচাই"},
        "desc": {
            "en": "Quick maternal risk check from your vitals.",
            "bn": "আপনার শারীরিক তথ্য থেকে দ্রুত ঝুঁকি যাচাই।",
        },
    },
    {
        "page": "alert",
        "icon": "🚨",
        "title": {"en": "Alert", "bn": "সতর্কতা"},
        "desc": {
            "en": "Spot danger signs that need emergency care.",
            "bn": "জরুরি সেবা প্রয়োজন এমন বিপদ চিহ্ন শনাক্ত করুন।",
        },
    },
    {
        "page": "referral",
        "icon": "🏥",
        "title": {"en": "Referral", "bn": "রেফারেল"},
        "desc": {
            "en": "Find the nearest hospital fast.",
            "bn": "দ্রুত নিকটস্থ হাসপাতাল খুঁজুন।",
        },
    },
    {
        "page": "timeline",
        "icon": "📅",
        "title": {"en": "Timeline", "bn": "টাইমলাইন"},
        "desc": {
            "en": "Week-by-week pregnancy tracking.",
            "bn": "সপ্তাহ অনুযায়ী গর্ভাবস্থা ট্র্যাকিং।",
        },
    },
    {
        "page": "nutrition",
        "icon": "🍎",
        "title": {"en": "Nutrition", "bn": "পুষ্টি"},
        "desc": {
            "en": "Local, affordable food guidance.",
            "bn": "স্থানীয়, সাশ্রয়ী খাবারের পরামর্শ।",
        },
    },
    {
        "page": "babycare",
        "icon": "🤱",
        "title": {"en": "BabyCare", "bn": "শিশুসেবা"},
        "desc": {
            "en": "Trusted newborn care basics.",
            "bn": "নির্ভরযোগ্য নবজাতক সেবার মূল বিষয়।",
        },
    },
]


# --------------------------------------------------------------------------- #
# Doctor AI starter questions (shown as quick chips).
# --------------------------------------------------------------------------- #
DOCTOR_STARTERS: List[Bilingual] = [
    {
        "en": "What foods should I eat during pregnancy?",
        "bn": "গর্ভাবস্থায় আমার কী খাবার খাওয়া উচিত?",
    },
    {
        "en": "I feel nauseous in the morning, what can I do?",
        "bn": "সকালে আমার বমি বমি লাগে, আমি কী করতে পারি?",
    },
    {
        "en": "How do I know if my baby is moving enough?",
        "bn": "আমার শিশু ঠিকমতো নড়াচড়া করছে কিনা কীভাবে বুঝব?",
    },
    {
        "en": "When should I go to the hospital for delivery?",
        "bn": "প্রসবের জন্য কখন হাসপাতালে যাওয়া উচিত?",
    },
    {
        "en": "How often should I breastfeed my newborn?",
        "bn": "নবজাতককে কত ঘন ঘন বুকের দুধ খাওয়াব?",
    },
]


# --------------------------------------------------------------------------- #
# Danger-sign checklist for Mago Alert.
# ``critical`` marks signs that always trigger the emergency banner.
# --------------------------------------------------------------------------- #
DANGER_SIGNS: List[Dict[str, object]] = [
    {
        "id": "bleeding",
        "critical": True,
        "label": {"en": "Vaginal bleeding", "bn": "যোনিপথে রক্তপাত"},
    },
    {
        "id": "headache",
        "critical": True,
        "label": {"en": "Severe headache", "bn": "তীব্র মাথাব্যথা"},
    },
    {
        "id": "fever",
        "critical": True,
        "label": {"en": "High fever", "bn": "উচ্চ জ্বর"},
    },
    {
        "id": "vision",
        "critical": True,
        "label": {"en": "Blurred vision", "bn": "ঝাপসা দৃষ্টি"},
    },
    {
        "id": "swelling",
        "critical": True,
        "label": {
            "en": "Sudden swelling of face/hands",
            "bn": "মুখ/হাত হঠাৎ ফুলে যাওয়া",
        },
    },
    {
        "id": "fetal",
        "critical": True,
        "label": {
            "en": "Reduced or no fetal movement",
            "bn": "ভ্রূণের নড়াচড়া কমে যাওয়া বা না হওয়া",
        },
    },
    {
        "id": "convulsions",
        "critical": True,
        "label": {"en": "Convulsions / fits", "bn": "খিঁচুনি"},
    },
]


# --------------------------------------------------------------------------- #
# Emergency referral directory.
# division -> { districts -> { district, hospital, upazila, phone } }
# Phone numbers are illustrative dummy values.
# --------------------------------------------------------------------------- #
NATIONAL_EMERGENCY: Dict[str, str] = {
    "ambulance": "999",
    "health_line": "16263",
}

REFERRAL_DIRECTORY: Dict[str, Dict[str, Dict[str, str]]] = {
    "Dhaka": {
        "Dhaka": {
            "hospital": "Dhaka Medical College Hospital",
            "hospital_bn": "ঢাকা মেডিকেল কলেজ হাসপাতাল",
            "upazila": "Dhanmondi Upazila Health Complex",
            "upazila_bn": "ধানমন্ডি উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-2-55165088",
        },
        "Gazipur": {
            "hospital": "Shaheed Tajuddin Ahmad Medical College Hospital",
            "hospital_bn": "শহীদ তাজউদ্দীন আহমদ মেডিকেল কলেজ হাসপাতাল",
            "upazila": "Kaliakair Upazila Health Complex",
            "upazila_bn": "কালিয়াকৈর উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-1700-110011",
        },
        "Tangail": {
            "hospital": "Tangail General Hospital",
            "hospital_bn": "টাঙ্গাইল জেনারেল হাসপাতাল",
            "upazila": "Mirzapur Upazila Health Complex",
            "upazila_bn": "মির্জাপুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-1700-110012",
        },
    },
    "Chattogram": {
        "Chattogram": {
            "hospital": "Chittagong Medical College Hospital",
            "hospital_bn": "চট্টগ্রাম মেডিকেল কলেজ হাসপাতাল",
            "upazila": "Patiya Upazila Health Complex",
            "upazila_bn": "পটিয়া উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-31-630335",
        },
        "Cox's Bazar": {
            "hospital": "Cox's Bazar Sadar Hospital",
            "hospital_bn": "কক্সবাজার সদর হাসপাতাল",
            "upazila": "Ramu Upazila Health Complex",
            "upazila_bn": "রামু উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-1700-220011",
        },
        "Cumilla": {
            "hospital": "Cumilla Medical College Hospital",
            "hospital_bn": "কুমিল্লা মেডিকেল কলেজ হাসপাতাল",
            "upazila": "Laksam Upazila Health Complex",
            "upazila_bn": "লাকসাম উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-1700-220012",
        },
    },
    "Rajshahi": {
        "Rajshahi": {
            "hospital": "Rajshahi Medical College Hospital",
            "hospital_bn": "রাজশাহী মেডিকেল কলেজ হাসপাতাল",
            "upazila": "Paba Upazila Health Complex",
            "upazila_bn": "পবা উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-721-772150",
        },
        "Bogura": {
            "hospital": "Shaheed Ziaur Rahman Medical College Hospital",
            "hospital_bn": "শহীদ জিয়াউর রহমান মেডিকেল কলেজ হাসপাতাল",
            "upazila": "Sherpur Upazila Health Complex",
            "upazila_bn": "শেরপুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-1700-330011",
        },
    },
    "Khulna": {
        "Khulna": {
            "hospital": "Khulna Medical College Hospital",
            "hospital_bn": "খুলনা মেডিকেল কলেজ হাসপাতাল",
            "upazila": "Dumuria Upazila Health Complex",
            "upazila_bn": "ডুমুরিয়া উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-41-760350",
        },
        "Jashore": {
            "hospital": "Jashore 250 Bed General Hospital",
            "hospital_bn": "যশোর ২৫০ শয্যা জেনারেল হাসপাতাল",
            "upazila": "Jhikargacha Upazila Health Complex",
            "upazila_bn": "ঝিকরগাছা উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-1700-440011",
        },
    },
    "Sylhet": {
        "Sylhet": {
            "hospital": "Sylhet MAG Osmani Medical College Hospital",
            "hospital_bn": "সিলেট এম এ জি ওসমানী মেডিকেল কলেজ হাসপাতাল",
            "upazila": "Beanibazar Upazila Health Complex",
            "upazila_bn": "বিয়ানীবাজার উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-821-713667",
        },
        "Moulvibazar": {
            "hospital": "Moulvibazar 250 Bed Sadar Hospital",
            "hospital_bn": "মৌলভীবাজার ২৫০ শয্যা সদর হাসপাতাল",
            "upazila": "Sreemangal Upazila Health Complex",
            "upazila_bn": "শ্রীমঙ্গল উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-1700-550011",
        },
    },
    "Barishal": {
        "Barishal": {
            "hospital": "Sher-e-Bangla Medical College Hospital",
            "hospital_bn": "শের-ই-বাংলা মেডিকেল কলেজ হাসপাতাল",
            "upazila": "Bakerganj Upazila Health Complex",
            "upazila_bn": "বাকেরগঞ্জ উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-431-2173504",
        },
        "Patuakhali": {
            "hospital": "Patuakhali Medical College Hospital",
            "hospital_bn": "পটুয়াখালী মেডিকেল কলেজ হাসপাতাল",
            "upazila": "Galachipa Upazila Health Complex",
            "upazila_bn": "গলাচিপা উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-1700-660011",
        },
    },
    "Rangpur": {
        "Rangpur": {
            "hospital": "Rangpur Medical College Hospital",
            "hospital_bn": "রংপুর মেডিকেল কলেজ হাসপাতাল",
            "upazila": "Mithapukur Upazila Health Complex",
            "upazila_bn": "মিঠাপুকুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-521-62303",
        },
        "Dinajpur": {
            "hospital": "Dinajpur M Abdur Rahim Medical College Hospital",
            "hospital_bn": "দিনাজপুর এম আব্দুর রহিম মেডিকেল কলেজ হাসপাতাল",
            "upazila": "Birampur Upazila Health Complex",
            "upazila_bn": "বিরামপুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-1700-770011",
        },
    },
    "Mymensingh": {
        "Mymensingh": {
            "hospital": "Mymensingh Medical College Hospital",
            "hospital_bn": "ময়মনসিংহ মেডিকেল কলেজ হাসপাতাল",
            "upazila": "Trishal Upazila Health Complex",
            "upazila_bn": "ত্রিশাল উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-91-66063",
        },
        "Jamalpur": {
            "hospital": "Jamalpur General Hospital",
            "hospital_bn": "জামালপুর জেনারেল হাসপাতাল",
            "upazila": "Sarishabari Upazila Health Complex",
            "upazila_bn": "সরিষাবাড়ী উপজেলা স্বাস্থ্য কমপ্লেক্স",
            "phone": "+880-1700-880011",
        },
    },
}


# --------------------------------------------------------------------------- #
# Nutrition guidance — localized for Bangladesh.
# --------------------------------------------------------------------------- #
NUTRITION_GUIDE: Dict[str, Dict[str, object]] = {
    "iron": {
        "title": {"en": "Iron-rich foods", "bn": "আয়রন সমৃদ্ধ খাবার"},
        "icon": "🥬",
        "items": {
            "en": [
                "Spinach, red amaranth (lal shak) and other leafy greens",
                "Liver, beef and small fish (e.g. mola)",
                "Lentils (dal), chickpeas and beans",
                "Dates and raisins",
            ],
            "bn": [
                "পালং শাক, লাল শাক ও অন্যান্য শাক",
                "কলিজা, গরুর মাংস ও ছোট মাছ (যেমন মলা)",
                "ডাল, ছোলা ও শিম",
                "খেজুর ও কিশমিশ",
            ],
        },
    },
    "protein": {
        "title": {"en": "Protein", "bn": "প্রোটিন"},
        "icon": "🥚",
        "items": {
            "en": [
                "Eggs (1–2 per day)",
                "Fish, chicken and lean meat",
                "Milk, yogurt (doi) and lentils",
                "Nuts and seeds",
            ],
            "bn": [
                "ডিম (প্রতিদিন ১–২টি)",
                "মাছ, মুরগি ও চর্বিহীন মাংস",
                "দুধ, দই ও ডাল",
                "বাদাম ও বীজ",
            ],
        },
    },
    "calcium": {
        "title": {"en": "Calcium", "bn": "ক্যালসিয়াম"},
        "icon": "🥛",
        "items": {
            "en": [
                "Milk and yogurt every day",
                "Small fish eaten with bones",
                "Sesame seeds (til)",
                "Green leafy vegetables",
            ],
            "bn": [
                "প্রতিদিন দুধ ও দই",
                "কাঁটাসহ ছোট মাছ",
                "তিল",
                "সবুজ শাকসবজি",
            ],
        },
    },
    "water": {
        "title": {"en": "Water intake", "bn": "পানি পান"},
        "icon": "💧",
        "items": {
            "en": [
                "Drink 8–10 glasses of safe (boiled/filtered) water daily",
                "More water in hot weather or if you feel thirsty",
                "Fresh fruit (orange, guava) adds fluids and vitamin C",
            ],
            "bn": [
                "প্রতিদিন ৮–১০ গ্লাস নিরাপদ (ফোটানো/ফিল্টার) পানি পান করুন",
                "গরমে বা তৃষ্ণা পেলে আরও বেশি পানি",
                "তাজা ফল (কমলা, পেয়ারা) পানি ও ভিটামিন সি যোগায়",
            ],
        },
    },
    "avoid": {
        "title": {"en": "Foods to avoid", "bn": "এড়িয়ে চলুন"},
        "icon": "🚫",
        "items": {
            "en": [
                "Raw or half-cooked eggs, meat and fish",
                "Unpasteurized milk and street drinks of unknown source",
                "Too much tea/coffee (limit caffeine)",
                "Excess sugar, very salty and deep-fried street food",
            ],
            "bn": [
                "কাঁচা বা আধা-সিদ্ধ ডিম, মাংস ও মাছ",
                "অপাস্তুরিত দুধ ও অজানা উৎসের রাস্তার পানীয়",
                "অতিরিক্ত চা/কফি (ক্যাফেইন সীমিত করুন)",
                "অতিরিক্ত চিনি, খুব লবণাক্ত ও ডুবো তেলে ভাজা খাবার",
            ],
        },
    },
}


# --------------------------------------------------------------------------- #
# Newborn care topics for Mago BabyCare.
# --------------------------------------------------------------------------- #
BABYCARE_TOPICS: List[Dict[str, object]] = [
    {
        "icon": "🤱",
        "title": {"en": "Breastfeeding", "bn": "বুকের দুধ খাওয়ানো"},
        "body": {
            "en": "Start breastfeeding within the first hour of birth. Give only "
            "breast milk for the first 6 months — no water, honey or other "
            "food. Feed on demand, day and night (8–12 times a day).",
            "bn": "জন্মের প্রথম এক ঘণ্টার মধ্যে বুকের দুধ খাওয়ানো শুরু করুন। প্রথম "
            "৬ মাস শুধু বুকের দুধ দিন — পানি, মধু বা অন্য খাবার নয়। দিনে-রাতে "
            "চাহিদা অনুযায়ী (দিনে ৮–১২ বার) খাওয়ান।",
        },
    },
    {
        "icon": "🛁",
        "title": {"en": "Bathing", "bn": "গোসল করানো"},
        "body": {
            "en": "Wait 24 hours before the first bath. Use warm (not hot) water "
            "in a warm room. Keep the umbilical stump dry until it falls off. "
            "A daily bath is not required — 2–3 times a week is enough.",
            "bn": "প্রথম গোসলের আগে ২৪ ঘণ্টা অপেক্ষা করুন। উষ্ণ ঘরে কুসুম গরম (গরম "
            "নয়) পানি ব্যবহার করুন। নাড়ি না পড়া পর্যন্ত শুকনো রাখুন। প্রতিদিন "
            "গোসল প্রয়োজন নেই — সপ্তাহে ২–৩ বার যথেষ্ট।",
        },
    },
    {
        "icon": "🩹",
        "title": {"en": "Umbilical cord care", "bn": "নাড়ির যত্ন"},
        "body": {
            "en": "Keep the cord stump clean and dry. Do not apply anything on "
            "it. Fold the diaper below it. It usually falls off in 1–2 weeks. "
            "See a doctor if there is redness, pus or bad smell.",
            "bn": "নাড়ি পরিষ্কার ও শুকনো রাখুন। এতে কিছু লাগাবেন না। ডায়াপার নাড়ির "
            "নিচে ভাঁজ করুন। সাধারণত ১–২ সপ্তাহে পড়ে যায়। লালভাব, পুঁজ বা "
            "দুর্গন্ধ হলে ডাক্তার দেখান।",
        },
    },
    {
        "icon": "😴",
        "title": {"en": "Sleep", "bn": "ঘুম"},
        "body": {
            "en": "Newborns sleep 14–17 hours a day in short stretches. Always "
            "lay the baby on the back to sleep, on a firm flat surface, away "
            "from soft pillows and blankets over the face.",
            "bn": "নবজাতক দিনে ১৪–১৭ ঘণ্টা অল্প অল্প করে ঘুমায়। সবসময় শিশুকে চিৎ "
            "করে শক্ত সমতল জায়গায় ঘুম পাড়ান, মুখের উপর নরম বালিশ-কম্বল রাখবেন না।",
        },
    },
    {
        "icon": "💉",
        "title": {"en": "Vaccination", "bn": "টিকা"},
        "body": {
            "en": "Follow the EPI schedule. BCG, OPV and Hepatitis B start at "
            "birth. Keep the vaccination card safe and never skip a dose — "
            "vaccines are free at government centres.",
            "bn": "ইপিআই সূচি অনুসরণ করুন। বিসিজি, ওপিভি ও হেপাটাইটিস বি জন্মের "
            "সময় শুরু হয়। টিকা কার্ড যত্নে রাখুন এবং কোনো ডোজ বাদ দেবেন না — "
            "সরকারি কেন্দ্রে টিকা বিনামূল্যে।",
        },
    },
    {
        "icon": "🌡️",
        "title": {"en": "Fever", "bn": "জ্বর"},
        "body": {
            "en": "In a baby under 3 months, any fever (100.4°F / 38°C or more) "
            "is an emergency — go to a doctor immediately. Do not give adult "
            "medicine. Keep feeding breast milk and keep the baby comfortable.",
            "bn": "৩ মাসের কম বয়সী শিশুর যেকোনো জ্বর (১০০.৪°F / ৩৮°C বা বেশি) "
            "জরুরি — অবিলম্বে ডাক্তারের কাছে যান। বড়দের ওষুধ দেবেন না। বুকের দুধ "
            "খাওয়ানো চালিয়ে যান এবং শিশুকে আরামে রাখুন।",
        },
    },
]


# --------------------------------------------------------------------------- #
# Learn library — expandable cards grouped by category.
# --------------------------------------------------------------------------- #
LEARN_LIBRARY: List[Dict[str, object]] = [
    {
        "category": {"en": "Pregnancy", "bn": "গর্ভাবস্থা"},
        "icon": "🤰",
        "articles": [
            {
                "q": {
                    "en": "How many antenatal check-ups do I need?",
                    "bn": "আমার কতবার গর্ভকালীন চেক-আপ দরকার?",
                },
                "a": {
                    "en": "At least 4 antenatal visits are recommended — around "
                    "weeks 12, 26, 32 and 38. More visits if you have any risk "
                    "condition. Each visit checks BP, weight, the baby and "
                    "warning signs.",
                    "bn": "অন্তত ৪টি গর্ভকালীন ভিজিট পরামর্শ দেওয়া হয় — প্রায় ১২, "
                    "২৬, ৩২ ও ৩৮ সপ্তাহে। ঝুঁকি থাকলে আরও বেশি। প্রতিবার প্রেশার, "
                    "ওজন, শিশু ও বিপদ চিহ্ন দেখা হয়।",
                },
            },
            {
                "q": {
                    "en": "Why are iron and folic acid tablets important?",
                    "bn": "আয়রন ও ফলিক অ্যাসিড ট্যাবলেট কেন গুরুত্বপূর্ণ?",
                },
                "a": {
                    "en": "They prevent anaemia in the mother and protect the "
                    "baby's brain and spine. Take them daily as advised by your "
                    "health worker, ideally with food and not with tea.",
                    "bn": "এগুলো মায়ের রক্তস্বল্পতা প্রতিরোধ করে এবং শিশুর মস্তিষ্ক ও "
                    "মেরুদণ্ড রক্ষা করে। স্বাস্থ্যকর্মীর পরামর্শ অনুযায়ী প্রতিদিন, "
                    "খাবারের সাথে নিন, চায়ের সাথে নয়।",
                },
            },
        ],
    },
    {
        "category": {"en": "Nutrition", "bn": "পুষ্টি"},
        "icon": "🍎",
        "articles": [
            {
                "q": {
                    "en": "How much extra should I eat while pregnant?",
                    "bn": "গর্ভাবস্থায় কতটা বেশি খাওয়া উচিত?",
                },
                "a": {
                    "en": "You do not need to 'eat for two'. One extra small meal "
                    "or healthy snack a day is enough. Focus on variety — rice, "
                    "dal, vegetables, fish/egg and fruit.",
                    "bn": "'দুজনের জন্য খাওয়া' প্রয়োজন নেই। দিনে একটি অতিরিক্ত ছোট "
                    "খাবার বা স্বাস্থ্যকর নাশতা যথেষ্ট। বৈচিত্র্যে মন দিন — ভাত, "
                    "ডাল, সবজি, মাছ/ডিম ও ফল।",
                },
            }
        ],
    },
    {
        "category": {"en": "Delivery", "bn": "প্রসব"},
        "icon": "🏥",
        "articles": [
            {
                "q": {
                    "en": "When should I go to the facility for delivery?",
                    "bn": "প্রসবের জন্য কখন কেন্দ্রে যাওয়া উচিত?",
                },
                "a": {
                    "en": "Go when contractions are regular and strong, if your "
                    "water breaks, or if you see bleeding. Plan a skilled, "
                    "facility-based delivery in advance and keep transport ready.",
                    "bn": "ব্যথা নিয়মিত ও জোরালো হলে, পানি ভাঙলে, বা রক্তপাত দেখলে "
                    "যান। আগে থেকেই দক্ষ হাতে কেন্দ্রে প্রসবের পরিকল্পনা করুন এবং "
                    "যাতায়াত প্রস্তুত রাখুন।",
                },
            }
        ],
    },
    {
        "category": {"en": "Breastfeeding", "bn": "বুকের দুধ"},
        "icon": "🤱",
        "articles": [
            {
                "q": {
                    "en": "Is my milk enough for the baby?",
                    "bn": "আমার দুধ কি শিশুর জন্য যথেষ্ট?",
                },
                "a": {
                    "en": "If the baby wets 6+ nappies a day, feeds well and is "
                    "gaining weight, your milk is enough. Feeding more often "
                    "makes more milk. Avoid bottles and formula in the early "
                    "months unless advised by a doctor.",
                    "bn": "শিশু দিনে ৬+ বার প্রস্রাব করলে, ভালোভাবে দুধ খেলে ও ওজন "
                    "বাড়লে আপনার দুধ যথেষ্ট। বেশি বার খাওয়ালে দুধ বেশি হয়। "
                    "ডাক্তারের পরামর্শ ছাড়া প্রথম মাসগুলোতে বোতল ও ফর্মুলা এড়িয়ে চলুন।",
                },
            }
        ],
    },
    {
        "category": {"en": "Newborn care", "bn": "নবজাতক সেবা"},
        "icon": "👶",
        "articles": [
            {
                "q": {
                    "en": "How do I keep my newborn warm?",
                    "bn": "নবজাতককে কীভাবে উষ্ণ রাখব?",
                },
                "a": {
                    "en": "Skin-to-skin contact on the mother's chest (kangaroo "
                    "care) keeps the baby warm, especially for small babies. Dress "
                    "the baby in one more layer than you wear and cover the head.",
                    "bn": "মায়ের বুকে ত্বকে-ত্বকে রাখা (ক্যাঙ্গারু কেয়ার) শিশুকে উষ্ণ "
                    "রাখে, বিশেষ করে ছোট শিশুদের। আপনার চেয়ে এক স্তর বেশি কাপড় "
                    "পরান এবং মাথা ঢেকে রাখুন।",
                },
            }
        ],
    },
    {
        "category": {"en": "Family planning", "bn": "পরিবার পরিকল্পনা"},
        "icon": "👨‍👩‍👧",
        "articles": [
            {
                "q": {
                    "en": "How long should I wait before the next baby?",
                    "bn": "পরের সন্তানের আগে কতদিন অপেক্ষা করা উচিত?",
                },
                "a": {
                    "en": "Waiting at least 2 years between births is safer for "
                    "the mother and baby. Many free, safe methods are available — "
                    "talk to your health worker about what suits you.",
                    "bn": "দুই সন্তানের মধ্যে অন্তত ২ বছর অপেক্ষা মা ও শিশুর জন্য "
                    "নিরাপদ। অনেক বিনামূল্যের, নিরাপদ পদ্ধতি আছে — আপনার জন্য কোনটি "
                    "উপযুক্ত তা স্বাস্থ্যকর্মীর সাথে আলোচনা করুন।",
                },
            }
        ],
    },
]
