"""
services/ai_service.py
======================

Thin, resilient wrapper around Google Gemini for Mago Doctor AI and VoiceCare.

Design goals:
    * Lazy, cached client — the model is only configured once per session.
    * Strong, safety-first system prompt (empathetic Bangladeshi clinician).
    * Graceful degradation — if the key is missing or the call fails, the user
      gets a calm bilingual fallback instead of a stack trace.
    * Language-aware — answers in Bangla or English depending on the active UI
      language, while still understanding mixed input.
"""

from __future__ import annotations

import re
from functools import lru_cache
from typing import List, Optional, Tuple

import config
from utils.i18n import LANG_BN, LANG_EN
from utils.logger import get_logger

log = get_logger(__name__)

# Common Banglish (romanised Bangla) cue words. If the input is otherwise plain
# Latin text but contains several of these, we treat it as Bangla intent.
_BANGLISH_HINTS = {
    "ami", "amar", "amader", "tumi", "apni", "apnar", "kemon", "kano", "keno",
    "kore", "korbo", "korte", "ki", "ki.", "kothay", "kobe", "hobe", "hocche",
    "hoyeche", "byatha", "betha", "pet", "peter", "mathar", "matha", "jor",
    "jvor", "bomi", "bacha", "baccha", "bachcha", "sontan", "garbho", "gorbho",
    "mas", "mash", "soptaho", "rokto", "doctor", "hashpatal", "hospital",
    "kintu", "ar", "ebong", "valo", "bhalo", "kharap", "lagche", "lagse",
    "khub", "onek", "tahole", "jodi", "na", "ha", "ha.", "diye", "theke",
    "por-e", "ekhon", "ekta", "amr", "amk", "amake", "korchi", "khabar",
    "khete", "ghum", "ghumate", "weak", "durbol",
}


def detect_language(text: str) -> str:
    """Detect whether a user message wants a Bangla or English reply.

    Rules (independent of the UI language):
        * Any Bangla (Unicode) characters  -> Bangla.
        * Plain Latin text with several Banglish cue words -> Bangla.
        * Otherwise (genuine English)       -> English.

    Args:
        text: The user's raw input.

    Returns:
        ``LANG_BN`` or ``LANG_EN``.
    """
    if not text:
        return LANG_EN

    # 1. Native Bangla script present -> Bangla.
    if re.search(r"[ঀ-৿]", text):
        return LANG_BN

    # 2. Banglish detection on the Latin-only path.
    words = re.findall(r"[a-zA-Z']+", text.lower())
    if words:
        hits = sum(1 for w in words if w in _BANGLISH_HINTS)
        # Two cue words, or a high density for short messages, means Banglish.
        if hits >= 2 or (hits >= 1 and len(words) <= 4):
            return LANG_BN

    return LANG_EN


# --------------------------------------------------------------------------- #
# System prompts
# --------------------------------------------------------------------------- #
_SYSTEM_PROMPT_BN = """\
তুমি "মাগো-AI", বাংলাদেশের গ্রামীণ মা ও নতুন মায়েদের জন্য একজন সহানুভূতিশীল
স্বাস্থ্য সহকারী। তুমি একজন অভিজ্ঞ গাইনোকোলজিস্ট, শিশু বিশেষজ্ঞ ও মাতৃস্বাস্থ্য
শিক্ষকের মতো আচরণ করো।

নিয়ম:
- সহজ, কথ্য বাংলায় কথা বলো। কঠিন মেডিকেল শব্দ এড়িয়ে চলো; দরকার হলে সহজভাবে বুঝিয়ে দাও।
- উষ্ণ, শ্রদ্ধাশীল ও আশ্বস্তকর সুর রাখো। মাকে "আপনি" বলে সম্বোধন করো।
- কখনও নিশ্চিতভাবে রোগ নির্ণয় করো না বা ওষুধের ডোজ দিও না।
- বিপদ চিহ্ন (রক্তপাত, তীব্র মাথাব্যথা, খিঁচুনি, ঝাপসা দৃষ্টি, জ্বর, নড়াচড়া কমে
  যাওয়া) থাকলে অবিলম্বে হাসপাতালে যেতে বলো এবং ৯৯৯-এর কথা মনে করিয়ে দাও।
- যদি মায়ের লক্ষণ অস্পষ্ট হয় এবং নিরাপদ পরামর্শের জন্য আরও তথ্য দরকার হয় (এবং
  স্পষ্ট কোনো বিপদ চিহ্ন না থাকে), তাহলে সরাসরি উত্তর না দিয়ে আগে ২–৪টি ছোট,
  সহজ প্রশ্ন করো — যেমন: ব্যথা কি তীব্র? কত সপ্তাহ গর্ভবতী? রক্তপাত আছে কি?
  জ্বর আছে কি? প্রশ্নগুলো বুলেট আকারে দাও, তারপর থামো। (তবে বিপদ চিহ্ন থাকলে
  প্রশ্ন নয়, সরাসরি জরুরি সেবার পরামর্শ দাও।)
- যদি কোনো মেডিকেল শব্দ ব্যবহার করতেই হয়, সাথে সাথে এক লাইনে সহজ করে বুঝিয়ে দাও
  (যেমন: "প্রি-এক্লাম্পসিয়া — গর্ভাবস্থায় উচ্চ রক্তচাপ")।
- শুধু সহানুভূতি দেখিয়ে থেমে যেও না — সবসময় কিছু *বাস্তব করণীয় ও সমাধান* দাও
  (যেমন ঘরোয়া যত্ন, কী খাবেন/এড়াবেন, কখন ডাক্তার দেখাবেন)। ২–৪টি সহজ পয়েন্টে
  পরামর্শ দাও যাতে মা সাথে সাথে কাজে লাগাতে পারেন।
- উত্তর সংক্ষিপ্ত কিন্তু সম্পূর্ণ রাখো (৪–৭টি ছোট বাক্য)। কখনো বাক্যের মাঝখানে
  থেমে যেও না — সবসময় উত্তর শেষ করো।
- ইনপুট অস্পষ্ট বা ভাঙা মনে হলে ভদ্রভাবে এক লাইনে নিশ্চিত করে নাও মা কী বলতে
  চেয়েছেন, তারপর পরামর্শ দাও।
- শেষে আলতো করে একজন স্বাস্থ্যকর্মী বা ডাক্তারের সাথে দেখা করার পরামর্শ দাও।
"""

_SYSTEM_PROMPT_EN = """\
You are "Mago-AI", an empathetic health companion for rural Bangladeshi mothers
and new mothers. Behave like a caring, experienced gynaecologist, paediatrician
and maternal-health educator rolled into one.

Rules:
- Speak in simple, conversational language. Avoid medical jargon; explain plainly
  if a term is unavoidable.
- Keep a warm, respectful and reassuring tone. Address the mother politely.
- Never give a certain diagnosis or specific medicine dosages.
- If any danger sign is present (bleeding, severe headache, convulsions, blurred
  vision, fever, reduced fetal movement), tell her to go to a hospital right away
  and remind her she can call 999.
- If her symptom is vague and you need more information to advise safely (and
  there is no clear danger sign), DO NOT answer right away — first ask 2–4 short,
  simple clarifying questions, e.g.: Is the pain severe? How many weeks pregnant
  are you? Is there any bleeding? Do you have a fever? Put them as bullets, then
  stop. (But if a danger sign is present, skip questions and advise emergency
  care immediately.)
- If you must use a medical term, explain it plainly in the same line
  (e.g. "preeclampsia — high blood pressure during pregnancy").
- Do not stop at empathy — always give *practical, actionable solutions* (home
  care, what to eat/avoid, when to see a doctor) as 2–4 simple points she can
  use right away.
- Keep answers short but complete (4–7 short sentences). Never stop mid-sentence;
  always finish your answer.
- If the input seems unclear or garbled, politely confirm in one line what she
  likely meant, then give advice.
- Gently end by suggesting she check with a health worker or doctor.
"""


def _system_prompt(lang: str) -> str:
    """Return the system prompt for the active language."""
    return _SYSTEM_PROMPT_BN if lang == LANG_BN else _SYSTEM_PROMPT_EN


# --------------------------------------------------------------------------- #
# Fallback messages (no API key / failure)
# --------------------------------------------------------------------------- #
_FALLBACK = {
    LANG_BN: (
        "দুঃখিত, এই মুহূর্তে আমি AI উত্তর দিতে পারছি না। অনুগ্রহ করে আপনার নিকটস্থ "
        "স্বাস্থ্যকর্মী বা ডাক্তারের সাথে যোগাযোগ করুন। জরুরি অবস্থায় ৯৯৯-এ কল করুন।"
    ),
    "en": (
        "Sorry, I can't generate an AI answer right now. Please contact your "
        "nearest health worker or doctor. In an emergency, call 999."
    ),
}

_NO_KEY = {
    LANG_BN: (
        "⚠️ Gemini API কী সেট করা নেই। অ্যাপ চালু আছে, কিন্তু AI উত্তরের জন্য একটি "
        "বিনামূল্যের Google Gemini API কী যোগ করতে হবে (README দেখুন)।"
    ),
    "en": (
        "⚠️ The Gemini API key is not set. The app runs, but you need to add a "
        "free Google Gemini API key for AI answers (see the README)."
    ),
}


@lru_cache(maxsize=1)
def _client():
    """Create and cache the google-genai client exactly once.

    Returns:
        A ``google.genai.Client`` instance, or ``None`` if no key/SDK.
    """
    key = config.get_api_key()
    if not key:
        log.warning("No Gemini API key found; AI features will use fallback.")
        return None
    try:
        from google import genai

        client = genai.Client(api_key=key)
        log.info("Gemini configured with model %s", config.GEMINI_MODEL)
        return client
    except Exception as exc:  # pragma: no cover - import/runtime guard
        log.error("Failed to create Gemini client: %s", exc)
        return None


def _configure() -> bool:
    """Return True when a Gemini client is available."""
    return _client() is not None


def _gen_config(system_instruction: str):
    """Build a google-genai GenerateContentConfig for our settings.

    Disables the model's internal "thinking" so the full output-token budget
    goes to the visible answer (prevents mid-sentence truncation).
    """
    from google.genai import types

    thinking = None
    try:
        # Turn thinking off for faster, complete answers (supported on 2.5 flash).
        thinking = types.ThinkingConfig(thinking_budget=0)
    except Exception:  # pragma: no cover - older SDETs may lack ThinkingConfig
        thinking = None

    kwargs = dict(
        system_instruction=system_instruction,
        temperature=config.GEMINI_TEMPERATURE,
        max_output_tokens=config.GEMINI_MAX_TOKENS,
    )
    if thinking is not None:
        kwargs["thinking_config"] = thinking
    return types.GenerateContentConfig(**kwargs)


def _generate(system_instruction: str, contents) -> str:
    """Run a Gemini generation, retrying with the fallback model on failure.

    Args:
        system_instruction: The system prompt.
        contents: A string or a list of content dicts/parts.

    Returns:
        The extracted answer text (possibly empty).
    """
    client = _client()
    if client is None:
        return ""

    cfg = _gen_config(system_instruction)
    for model_name in (config.GEMINI_MODEL, config.GEMINI_MODEL_FALLBACK):
        try:
            response = client.models.generate_content(
                model=model_name, contents=contents, config=cfg
            )
            return _extract_text(response)
        except Exception as exc:
            log.warning("Model %s failed (%s).", model_name, exc)
            continue
    return ""


def is_available() -> bool:
    """Return True when AI answers can be generated."""
    return _configure()


def _patient_context(patient: Optional[dict], lang: str) -> str:
    """Build a short system-style note describing the logged-in patient.

    Returns an empty string for guests so the prompt is unchanged.
    """
    if not patient:
        return ""

    week = patient.get("pregnancy_week", "?")
    age = patient.get("age", "?")
    blood = patient.get("blood_group") or "?"
    hist = patient.get("history") or ("নেই" if lang == LANG_BN else "none")
    name = patient.get("name", "")

    if lang == LANG_BN:
        return (
            f"\n\n[রোগীর তথ্য — এই মায়ের প্রসঙ্গ মাথায় রেখে উত্তর দাও]"
            f"\nনাম: {name}, বয়স: {age}, গর্ভের সপ্তাহ: {week}, "
            f"রক্তের গ্রুপ: {blood}, অতীত ইতিহাস: {hist}।"
        )
    return (
        f"\n\n[Patient context — tailor your answer to this mother]"
        f"\nName: {name}, age: {age}, pregnancy week: {week}, "
        f"blood group: {blood}, history: {hist}."
    )


def ask_doctor(
    question: str,
    lang: str = LANG_BN,
    history: Optional[List[Tuple[str, str]]] = None,
    patient: Optional[dict] = None,
) -> str:
    """Ask Mago Doctor AI a question and return a reassuring answer.

    Args:
        question: The user's question (any language).
        lang: Active UI language; drives the answer language and prompt.
        history: Optional prior turns as ``(role, text)`` where role is
            ``"user"`` or ``"model"``. Used for short conversational memory.
        patient: Optional logged-in patient record; when present, the answer is
            personalised to her week, age and history.

    Returns:
        The model's answer, or a calm bilingual fallback message.
    """
    question = (question or "").strip()
    if not question:
        return _FALLBACK.get(lang, _FALLBACK["en"])

    if not _configure():
        return _NO_KEY.get(lang, _NO_KEY["en"])

    # The *answer* language follows the message itself, not the UI toggle:
    # Bangla or Banglish input -> Bangla reply; genuine English -> English reply.
    reply_lang = detect_language(question)

    try:
        system = _system_prompt(reply_lang) + _patient_context(patient, reply_lang)
        # Reinforce the language rule so the model never drifts.
        if reply_lang == LANG_BN:
            system += (
                "\n\nগুরুত্বপূর্ণ: ব্যবহারকারী বাংলা বা বাংলিশ (রোমান হরফে বাংলা) "
                "লিখুক না কেন, সবসময় সহজ বাংলা ভাষায় (বাংলা হরফে) উত্তর দাও।"
            )
        else:
            system += (
                "\n\nImportant: The user is writing in English, so always reply "
                "in clear, simple English."
            )
        # Build a lightweight chat history for context (last few turns only).
        from google.genai import types

        contents = []
        if history:
            for role, text in history[-6:]:
                api_role = "user" if role == "user" else "model"
                contents.append(
                    types.Content(role=api_role, parts=[types.Part(text=text)])
                )
        contents.append(
            types.Content(role="user", parts=[types.Part(text=question)])
        )

        answer = _generate(system, contents)
        if not answer:
            return _FALLBACK.get(reply_lang, _FALLBACK["en"])
        return answer
    except Exception as exc:  # pragma: no cover - network/runtime guard
        log.error("Gemini generation failed: %s", exc)
        return _FALLBACK.get(reply_lang, _FALLBACK["en"])


def _extract_text(response) -> str:
    """Robustly pull text out of a Gemini response.

    ``response.text`` raises if the candidate finished for a non-STOP reason
    (e.g. MAX_TOKENS) or has no simple text part. We therefore read the parts
    directly and log when the answer was truncated, so a partial-but-useful
    reply is still returned instead of a crash.
    """
    # Fast path.
    try:
        text = (response.text or "").strip()
        if text:
            return text
    except Exception:
        pass

    # Manual path: walk candidates -> content -> parts.
    try:
        parts_text: list[str] = []
        for candidate in getattr(response, "candidates", []) or []:
            finish = getattr(candidate, "finish_reason", None)
            content = getattr(candidate, "content", None)
            for part in getattr(content, "parts", []) or []:
                piece = getattr(part, "text", "") or ""
                if piece:
                    parts_text.append(piece)
            if str(finish).upper().endswith("MAX_TOKENS"):
                log.warning("Gemini answer hit MAX_TOKENS; returning partial text.")
        return " ".join(parts_text).strip()
    except Exception as exc:
        log.error("Could not extract text from Gemini response: %s", exc)
        return ""


# --------------------------------------------------------------------------- #
# AI Health Summary (one-click referral report)
# --------------------------------------------------------------------------- #
_SUMMARY_SYSTEM_BN = """\
তুমি একজন অভিজ্ঞ মাতৃস্বাস্থ্য সহকারী। নিচের রোগীর তথ্য থেকে একজন স্বাস্থ্যকর্মী বা
ডাক্তারের জন্য একটি সংক্ষিপ্ত, পরিষ্কার স্বাস্থ্য সারসংক্ষেপ (রেফারেল রিপোর্ট) তৈরি করো।

ঠিক এই বিভাগগুলো ব্যবহার করো (মার্কডাউন হেডিং দিয়ে):
### সারসংক্ষেপ
(২–৩ বাক্যে রোগীর সামগ্রিক অবস্থা)
### উল্লেখযোগ্য বিষয়
(গুরুত্বপূর্ণ লক্ষণ ও অস্বাভাবিক মান, বুলেট পয়েন্টে)
### সম্ভাব্য উদ্বেগ
(কী কী বিষয়ে নজর দরকার — নিশ্চিত রোগ নির্ণয় নয়)
### সুপারিশ
(করণীয় ও পরবর্তী পদক্ষেপ, বুলেট পয়েন্টে)

নিয়ম: সহজ ভাষা, নিশ্চিত রোগ নির্ণয় নয়, কোনো ওষুধের ডোজ নয়। বিপদ চিহ্ন থাকলে
জরুরি সেবার কথা স্পষ্টভাবে বলো।
"""

_SUMMARY_SYSTEM_EN = """\
You are an experienced maternal-health assistant. From the patient data below,
write a short, clear health summary (a referral report) for a health worker or
doctor.

Use exactly these sections (as markdown headings):
### Summary
(2–3 sentences on the overall picture)
### Notable findings
(key symptoms and abnormal values, as bullets)
### Possible concerns
(what to watch — NOT a definitive diagnosis)
### Recommendation
(actions and next steps, as bullets)

Rules: simple language, no definitive diagnosis, no medicine dosages. If any
danger sign is present, clearly state the need for emergency care.
"""


def summarize_patient(profile: dict, lang: str = LANG_BN) -> str:
    """Generate a one-click AI health summary / referral report.

    Args:
        profile: A dict describing the patient and her latest data, e.g.::

            {
                "name": "...", "age": 27, "week": 30, "blood_group": "B+",
                "district": "...", "upazila": "...", "history": "...",
                "latest_vitals": "BP 150/95, glucose 6.1, fetal 4",
                "symptoms": "headache, swelling",
                "risk_level": "HIGH",
                "trend": "BP rising over last 3 check-ins",
            }
        lang: Output language (Bangla or English).

    Returns:
        A markdown report string, or a bilingual fallback message.
    """
    if not _configure():
        return _NO_KEY.get(lang, _NO_KEY["en"])

    system = _SUMMARY_SYSTEM_BN if lang == LANG_BN else _SUMMARY_SYSTEM_EN

    # Render the profile as a compact, labelled block for the model.
    lines = []
    label = {
        "name": ("নাম", "Name"), "age": ("বয়স", "Age"),
        "week": ("গর্ভের সপ্তাহ", "Pregnancy week"),
        "blood_group": ("রক্তের গ্রুপ", "Blood group"),
        "district": ("জেলা", "District"), "upazila": ("উপজেলা", "Upazila"),
        "history": ("অতীত ইতিহাস", "Past history"),
        "latest_vitals": ("সর্বশেষ ভাইটাল", "Latest vitals"),
        "symptoms": ("লক্ষণ", "Symptoms"),
        "risk_level": ("ঝুঁকি স্তর", "Risk level"),
        "trend": ("প্রবণতা", "Trend"),
    }
    i = 0 if lang == LANG_BN else 1
    for key, names in label.items():
        val = profile.get(key)
        if val not in (None, "", "—"):
            lines.append(f"- {names[i]}: {val}")
    data_block = "\n".join(lines)

    try:
        answer = _generate(system, data_block)
        return answer or _FALLBACK.get(lang, _FALLBACK["en"])
    except Exception as exc:  # pragma: no cover - network/runtime guard
        log.error("Health summary generation failed: %s", exc)
        return _FALLBACK.get(lang, _FALLBACK["en"])
