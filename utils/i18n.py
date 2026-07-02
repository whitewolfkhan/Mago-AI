"""
utils/i18n.py
=============

Lightweight bilingual (English / বাংলা) translation layer.

The UI is driven entirely by ``t("some.key")`` calls. The active language is
stored in ``st.session_state["lang"]`` and defaults to Bangla, since the
primary audience is rural Bangladeshi mothers.

Keys use dotted namespaces (e.g. ``"nav.home"``). A missing key returns the key
itself so problems are visible rather than silent.
"""

from __future__ import annotations

from typing import Dict

import streamlit as st

# Supported language codes.
LANG_EN = "en"
LANG_BN = "bn"
# The app opens in English by default; users can switch to Bangla in the sidebar.
DEFAULT_LANG = LANG_EN

# Human-readable labels used in the language switcher.
LANGUAGE_LABELS: Dict[str, str] = {
    LANG_BN: "🇧🇩 বাংলা",
    LANG_EN: "🇬🇧 English",
}


# --------------------------------------------------------------------------- #
# Translation table.  { key: { "en": "...", "bn": "..." } }
# --------------------------------------------------------------------------- #
TRANSLATIONS: Dict[str, Dict[str, str]] = {
    # ---- generic --------------------------------------------------------- #
    "app.tagline": {
        "en": "Smart Care for Moms, Better Tomorrows",
        "bn": "মায়ের জন্য স্মার্ট সেবা, সুন্দর আগামী",
    },
    "common.language": {"en": "Language", "bn": "ভাষা"},
    "common.theme": {"en": "Theme", "bn": "থিম"},
    "common.theme_light": {"en": "☀️ Light", "bn": "☀️ লাইট"},
    "common.theme_dark": {"en": "🌙 Dark", "bn": "🌙 ডার্ক"},
    "common.loading": {"en": "Please wait…", "bn": "অনুগ্রহ করে অপেক্ষা করুন…"},
    "common.thinking": {"en": "Mago is thinking…", "bn": "মাগো ভাবছে…"},
    "common.listening": {"en": "Listening…", "bn": "শুনছি…"},
    "common.speaking": {"en": "Preparing voice…", "bn": "কণ্ঠ তৈরি হচ্ছে…"},
    "common.error": {"en": "Something went wrong.", "bn": "কিছু একটা সমস্যা হয়েছে।"},
    "common.send": {"en": "Send", "bn": "পাঠান"},
    "common.clear": {"en": "Clear", "bn": "মুছুন"},
    "common.you": {"en": "You", "bn": "আপনি"},
    "common.mago": {"en": "Mago AI", "bn": "মাগো AI"},
    "common.disclaimer_short": {
        "en": "Educational guidance only — not a medical diagnosis.",
        "bn": "শুধুমাত্র শিক্ষামূলক পরামর্শ — কোনো চিকিৎসা নির্ণয় নয়।",
    },
    "common.save": {"en": "Save", "bn": "সংরক্ষণ"},
    "common.cancel": {"en": "Cancel", "bn": "বাতিল"},
    "common.optional": {"en": "optional", "bn": "ঐচ্ছিক"},
    "common.required": {"en": "required", "bn": "আবশ্যক"},
    "common.back": {"en": "Back", "bn": "ফিরে যান"},

    # ---- auth / account -------------------------------------------------- #
    "auth.account": {"en": "Patient Account", "bn": "রোগীর অ্যাকাউন্ট"},
    "auth.login": {"en": "Log in", "bn": "লগ ইন"},
    "auth.logout": {"en": "Log out", "bn": "লগ আউট"},
    "auth.register": {"en": "Register", "bn": "নিবন্ধন"},
    "auth.login_title": {"en": "Patient Login", "bn": "রোগী লগইন"},
    "auth.register_title": {"en": "New Patient Registration", "bn": "নতুন রোগী নিবন্ধন"},
    "auth.forgot_title": {"en": "Forgot PIN", "bn": "পিন ভুলে গেছেন"},
    "auth.forgot_hint": {
        "en": "Forgot your PIN? Confirm your details to set a new one.",
        "bn": "পিন ভুলে গেছেন? নতুন পিন সেট করতে আপনার তথ্য নিশ্চিত করুন।",
    },
    "auth.verify_btn": {"en": "Verify my identity", "bn": "আমার পরিচয় যাচাই করুন"},
    "auth.forgot_no_match": {
        "en": "Those details don't match any account. Check your phone, name "
        "and district.",
        "bn": "এই তথ্য কোনো অ্যাকাউন্টের সাথে মেলেনি। আপনার ফোন, নাম ও জেলা যাচাই করুন।",
    },
    "auth.forgot_verified": {
        "en": "Identity confirmed. Now set a new PIN.",
        "bn": "পরিচয় নিশ্চিত হয়েছে। এখন একটি নতুন পিন সেট করুন।",
    },
    "auth.new_pin": {"en": "New 4-digit PIN", "bn": "নতুন ৪-সংখ্যার পিন"},
    "auth.new_pin_confirm": {"en": "Confirm new PIN", "bn": "নতুন পিন নিশ্চিত করুন"},
    "auth.set_pin_btn": {"en": "Set new PIN", "bn": "নতুন পিন সেট করুন"},
    "auth.pin_reset_ok": {
        "en": "Your PIN has been reset. You are now logged in.",
        "bn": "আপনার পিন রিসেট হয়েছে। আপনি এখন লগ ইন করেছেন।",
    },
    "auth.phone": {"en": "Mobile number", "bn": "মোবাইল নম্বর"},
    "auth.pin": {"en": "4-digit PIN", "bn": "৪-সংখ্যার পিন"},
    "auth.pin_confirm": {"en": "Confirm PIN", "bn": "পিন নিশ্চিত করুন"},
    "auth.login_btn": {"en": "Log in", "bn": "লগ ইন করুন"},
    "auth.register_btn": {"en": "Create my account", "bn": "আমার অ্যাকাউন্ট তৈরি করুন"},
    "auth.have_account": {"en": "Already registered? Log in", "bn": "আগে নিবন্ধন করেছেন? লগ ইন করুন"},
    "auth.no_account": {"en": "New here? Register", "bn": "নতুন? নিবন্ধন করুন"},
    "auth.welcome": {"en": "Welcome", "bn": "স্বাগতম"},
    "auth.bad_login": {
        "en": "Mobile number or PIN is incorrect.",
        "bn": "মোবাইল নম্বর বা পিন সঠিক নয়।",
    },
    "auth.phone_taken": {
        "en": "This mobile number is already registered. Please log in.",
        "bn": "এই মোবাইল নম্বরটি ইতিমধ্যে নিবন্ধিত। অনুগ্রহ করে লগ ইন করুন।",
    },
    "auth.pin_mismatch": {"en": "The two PINs do not match.", "bn": "দুটি পিন মিলছে না।"},
    "auth.pin_format": {"en": "PIN must be 4 digits.", "bn": "পিন অবশ্যই ৪ সংখ্যার হতে হবে।"},
    "auth.registered": {
        "en": "Account created! Your patient code is",
        "bn": "অ্যাকাউন্ট তৈরি হয়েছে! আপনার রোগী কোড",
    },
    "auth.guest_note": {
        "en": "You can use all tools without an account. Register to save your "
        "history, get personalised advice and alert your family in emergencies.",
        "bn": "অ্যাকাউন্ট ছাড়াই সব টুল ব্যবহার করতে পারেন। ইতিহাস সংরক্ষণ, ব্যক্তিগত "
        "পরামর্শ ও জরুরি অবস্থায় পরিবারকে জানাতে নিবন্ধন করুন।",
    },

    # ---- registration fields -------------------------------------------- #
    "reg.name": {"en": "Full name", "bn": "পূর্ণ নাম"},
    "reg.age": {"en": "Age", "bn": "বয়স"},
    "reg.week": {"en": "Current pregnancy week", "bn": "বর্তমান গর্ভের সপ্তাহ"},
    "reg.blood": {"en": "Blood group", "bn": "রক্তের গ্রুপ"},
    "reg.history": {"en": "Past medical history", "bn": "অতীত চিকিৎসা ইতিহাস"},
    "reg.place": {"en": "Area / village / place", "bn": "এলাকা / গ্রাম / স্থান"},
    "reg.section_location": {"en": "Your location", "bn": "আপনার অবস্থান"},
    "reg.upazila": {"en": "Upazila", "bn": "উপজেলা"},
    "reg.village": {"en": "Village / area", "bn": "গ্রাম / এলাকা"},
    "reg.section_personal": {"en": "Your details", "bn": "আপনার তথ্য"},
    "reg.section_family": {"en": "Family / emergency contacts", "bn": "পরিবার / জরুরি যোগাযোগ"},
    "reg.family_hint": {
        "en": "We will email these people if a serious problem is detected.",
        "bn": "গুরুতর সমস্যা দেখা দিলে আমরা এই ব্যক্তিদের ইমেইল করব।",
    },
    "reg.contact_name": {"en": "Contact name", "bn": "যোগাযোগের নাম"},
    "reg.relation": {"en": "Relation", "bn": "সম্পর্ক"},
    "reg.contact_email": {"en": "Email", "bn": "ইমেইল"},

    # ---- patient portal -------------------------------------------------- #
    "portal.title": {"en": "👩 My Care Portal", "bn": "👩 আমার সেবা পোর্টাল"},
    "portal.subtitle": {
        "en": "Your personal pregnancy record, history and check-ins.",
        "bn": "আপনার ব্যক্তিগত গর্ভাবস্থার রেকর্ড, ইতিহাস ও চেক-আপ।",
    },
    "portal.profile": {"en": "Profile", "bn": "প্রোফাইল"},
    "portal.code": {"en": "Patient code", "bn": "রোগী কোড"},
    "portal.new_checkin": {"en": "New check-in", "bn": "নতুন চেক-আপ"},
    "portal.history": {"en": "Check-in history", "bn": "চেক-আপ ইতিহাস"},
    "portal.no_history": {
        "en": "No check-ins yet. Add your first one above.",
        "bn": "এখনো কোনো চেক-আপ নেই। উপরে প্রথমটি যোগ করুন।",
    },
    "portal.symptoms": {"en": "How are you feeling? (symptoms)", "bn": "আপনি কেমন আছেন? (লক্ষণ)"},
    "portal.save_checkin": {"en": "Save check-in", "bn": "চেক-আপ সংরক্ষণ"},
    "portal.checkin_saved": {"en": "Check-in saved.", "bn": "চেক-আপ সংরক্ষিত হয়েছে।"},
    "portal.trends": {"en": "Your trends", "bn": "আপনার প্রবণতা"},
    "portal.family_alerted": {
        "en": "Because this looked serious, we alerted your family:",
        "bn": "এটি গুরুতর মনে হওয়ায় আমরা আপনার পরিবারকে জানিয়েছি:",
    },
    "portal.family_sim": {
        "en": "Email not configured — this is a preview of the alert that "
        "would be sent:",
        "bn": "ইমেইল সেট করা নেই — যে সতর্কবার্তা পাঠানো হতো তার প্রিভিউ:",
    },
    "portal.donor_suggest": {
        "en": "Blood donors who may help",
        "bn": "যে রক্তদাতারা সাহায্য করতে পারেন",
    },

    # ---- health timeline ------------------------------------------------ #
    "portal.edit_profile": {"en": "Edit my profile & family contacts", "bn": "আমার তথ্য ও পরিবারের যোগাযোগ সম্পাদনা"},
    "portal.family_contacts": {"en": "Family / emergency contacts", "bn": "পরিবার / জরুরি যোগাযোগ"},
    "portal.family_contacts_hint": {
        "en": "Add up to 3 people. Everyone with an email will be alerted in an "
        "emergency.",
        "bn": "সর্বোচ্চ ৩ জন যোগ করুন। জরুরি অবস্থায় ইমেইল থাকা প্রত্যেককে সতর্ক "
        "করা হবে।",
    },
    "portal.save_changes": {"en": "Save changes", "bn": "পরিবর্তন সংরক্ষণ"},
    "portal.profile_updated": {"en": "Profile updated", "bn": "তথ্য হালনাগাদ হয়েছে"},
    "portal.timeline": {"en": "🤖 Health Timeline", "bn": "🤖 স্বাস্থ্য টাইমলাইন"},
    "portal.timeline_empty": {
        "en": "Your health journey will appear here as you use Mago.",
        "bn": "মাগো ব্যবহার করার সাথে সাথে আপনার স্বাস্থ্য যাত্রা এখানে দেখা যাবে।",
    },
    "timeline_ev.registered": {"en": "Registered with Mago-AI", "bn": "মাগো-AI তে নিবন্ধিত"},
    "timeline_ev.asked": {"en": "Asked Doctor AI", "bn": "ডাক্তার AI কে জিজ্ঞাসা"},
    "timeline_ev.referred": {"en": "Referred to", "bn": "রেফার করা হয়েছে"},
    "timeline_ev.improved": {"en": "Risk improved", "bn": "ঝুঁকি কমেছে"},
    "timeline_ev.summary": {"en": "Health summary generated", "bn": "স্বাস্থ্য সারসংক্ষেপ তৈরি"},
    "progress.complete": {"en": "complete", "bn": "সম্পন্ন"},
    "portal.donor_suggest_hint": {
        "en": "If blood is needed, these registered donors match your blood "
        "group. Confirm eligibility at the hospital before any transfusion.",
        "bn": "রক্তের প্রয়োজন হলে, এই নিবন্ধিত রক্তদাতারা আপনার রক্তের গ্রুপের সাথে "
        "মিলে যায়। রক্ত দেওয়ার আগে হাসপাতালে যোগ্যতা নিশ্চিত করুন।",
    },

    # ---- AI health summary (referral report) ---------------------------- #
    "summary.title": {"en": "🧾 AI Health Summary", "bn": "🧾 AI স্বাস্থ্য সারসংক্ষেপ"},
    "summary.subtitle": {
        "en": "One-click report you can show at a clinic or hospital.",
        "bn": "এক ক্লিকে রিপোর্ট, যা ক্লিনিক বা হাসপাতালে দেখাতে পারেন।",
    },
    "summary.generate": {"en": "🧾 Generate health summary", "bn": "🧾 স্বাস্থ্য সারসংক্ষেপ তৈরি করুন"},
    "summary.regenerate": {"en": "🔄 Regenerate", "bn": "🔄 আবার তৈরি করুন"},
    "summary.generating": {"en": "Preparing the report…", "bn": "রিপোর্ট তৈরি হচ্ছে…"},
    "summary.need_checkin": {
        "en": "Add at least one check-in first so the report has vitals to summarise.",
        "bn": "রিপোর্টে ভাইটাল রাখতে অন্তত একটি চেক-আপ যোগ করুন।",
    },
    "summary.report_for": {"en": "Referral report for", "bn": "রেফারেল রিপোর্ট —"},
    "summary.generated_on": {"en": "Generated on", "bn": "তৈরির তারিখ"},
    "summary.print_hint": {
        "en": "Tip: use your browser's Print (Ctrl+P) to save this as PDF.",
        "bn": "টিপ: PDF হিসেবে সংরক্ষণ করতে ব্রাউজারের প্রিন্ট (Ctrl+P) ব্যবহার করুন।",
    },
    "summary.download": {"en": "⬇️ Download report (.txt)", "bn": "⬇️ রিপোর্ট ডাউনলোড (.txt)"},
    "summary.none": {"en": "Not recorded", "bn": "উল্লেখ নেই"},

    # ---- admin ----------------------------------------------------------- #
    "admin.title": {"en": "🛡️ Admin Dashboard", "bn": "🛡️ অ্যাডমিন ড্যাশবোর্ড"},
    "admin.locked": {"en": "Admin access", "bn": "অ্যাডমিন প্রবেশ"},
    "admin.password": {"en": "Admin password", "bn": "অ্যাডমিন পাসওয়ার্ড"},
    "admin.enter": {"en": "Enter", "bn": "প্রবেশ"},
    "admin.wrong_pw": {"en": "Wrong password.", "bn": "পাসওয়ার্ড ভুল।"},
    "admin.kpi_patients": {"en": "Patients", "bn": "মোট রোগী"},
    "admin.kpi_checkins": {"en": "Check-ins", "bn": "চেক-আপ"},
    "admin.kpi_alerts": {"en": "Emergency alerts", "bn": "জরুরি সতর্কতা"},
    "admin.kpi_highrisk": {"en": "High-risk check-ins", "bn": "উচ্চ-ঝুঁকি চেক-আপ"},
    "admin.analytics": {"en": "Analytics", "bn": "বিশ্লেষণ"},
    "admin.patients_tab": {"en": "Patients", "bn": "রোগীগণ"},
    "admin.alerts_tab": {"en": "Alerts", "bn": "সতর্কতা"},
    "admin.donors_tab": {"en": "Blood Donors", "bn": "রক্তদাতা"},
    "admin.live_tab": {"en": "Live activity", "bn": "লাইভ কার্যক্রম"},
    "admin.risk_dist": {"en": "Risk distribution", "bn": "ঝুঁকি বণ্টন"},
    "admin.by_division": {"en": "Patients by division", "bn": "বিভাগ অনুযায়ী রোগী"},
    "admin.by_week": {"en": "Pregnancy weeks", "bn": "গর্ভের সপ্তাহ"},
    "admin.live_note": {
        "en": "Real-time activity in this running session.",
        "bn": "এই চলমান সেশনের রিয়েল-টাইম কার্যক্রম।",
    },
    "admin.no_data": {"en": "No data yet.", "bn": "এখনো কোনো তথ্য নেই।"},
    "admin.backend": {"en": "Database backend", "bn": "ডাটাবেস ব্যাকএন্ড"},

    # ---- navigation ------------------------------------------------------ #
    "nav.section": {"en": "Navigation", "bn": "মেনু"},
    "nav.home": {"en": "Home", "bn": "হোম"},
    "nav.voicecare": {"en": "VoiceCare", "bn": "ভয়েসকেয়ার"},
    "nav.doctor": {"en": "Doctor AI", "bn": "ডাক্তার AI"},
    "nav.riskscan": {"en": "RiskScan", "bn": "ঝুঁকি যাচাই"},
    "nav.alert": {"en": "Alert", "bn": "সতর্কতা"},
    "nav.referral": {"en": "Referral", "bn": "রেফারেল"},
    "nav.timeline": {"en": "Timeline", "bn": "টাইমলাইন"},
    "nav.nutrition": {"en": "Nutrition", "bn": "পুষ্টি"},
    "nav.babycare": {"en": "BabyCare", "bn": "শিশুসেবা"},
    "nav.learn": {"en": "Learn", "bn": "শিখুন"},
    "nav.blood": {"en": "Blood Donor", "bn": "রক্তদাতা"},
    "nav.about": {"en": "About", "bn": "পরিচিতি"},

    # ---- blood donor ---------------------------------------------------- #
    "blood.title": {"en": "🩸 Blood Donor", "bn": "🩸 রক্তদাতা"},
    "blood.subtitle": {
        "en": "Find a blood donor near you, or register to become one.",
        "bn": "কাছাকাছি রক্তদাতা খুঁজুন, অথবা নিজে রক্তদাতা হিসেবে নিবন্ধন করুন।",
    },
    "blood.tab_search": {"en": "🔍 Find a donor", "bn": "🔍 রক্তদাতা খুঁজুন"},
    "blood.tab_register": {"en": "➕ Become a donor", "bn": "➕ রক্তদাতা হোন"},
    "blood.name": {"en": "Your name", "bn": "আপনার নাম"},
    "blood.type": {"en": "Blood type", "bn": "রক্তের গ্রুপ"},
    "blood.phone": {"en": "Phone number", "bn": "ফোন নম্বর"},
    "blood.district": {"en": "District", "bn": "জেলা"},
    "blood.register_btn": {"en": "Register as donor", "bn": "রক্তদাতা হিসেবে নিবন্ধন"},
    "blood.registered": {
        "en": "Thank you! You are now registered as a blood donor. 🙏",
        "bn": "ধন্যবাদ! আপনি এখন রক্তদাতা হিসেবে নিবন্ধিত। 🙏",
    },
    "blood.consent": {
        "en": "Your name and phone will be visible to people searching for "
        "donors. Register only if you agree to be contacted.",
        "bn": "রক্তদাতা খুঁজছেন এমন মানুষ আপনার নাম ও ফোন দেখতে পাবেন। যোগাযোগে "
        "সম্মত হলেই নিবন্ধন করুন।",
    },
    "blood.search_type": {"en": "Needed blood type", "bn": "প্রয়োজনীয় রক্তের গ্রুপ"},
    "blood.search_district": {"en": "District", "bn": "জেলা"},
    "blood.any": {"en": "Any", "bn": "যেকোনো"},
    "blood.search_btn": {"en": "🔍 Search donors", "bn": "🔍 রক্তদাতা খুঁজুন"},
    "blood.results": {"en": "Matching donors", "bn": "মিল পাওয়া রক্তদাতা"},
    "blood.none_found": {
        "en": "No donors found for this filter yet. Try 'Any district', or "
        "ask people to register.",
        "bn": "এই ফিল্টারে এখনো কোনো রক্তদাতা নেই। 'যেকোনো জেলা' চেষ্টা করুন, অথবা "
        "মানুষকে নিবন্ধন করতে বলুন।",
    },
    "blood.call": {"en": "📞 Call", "bn": "📞 কল করুন"},
    "blood.disclaimer": {
        "en": "Please confirm the donor's eligibility and blood type at the "
        "hospital before any transfusion.",
        "bn": "রক্ত দেওয়ার আগে হাসপাতালে রক্তদাতার যোগ্যতা ও রক্তের গ্রুপ নিশ্চিত করুন।",
    },
    "blood.total": {"en": "Registered donors", "bn": "নিবন্ধিত রক্তদাতা"},
    "blood.setup_needed": {
        "en": "Blood donor storage is not set up yet. Run the donors table SQL "
        "in Supabase (see schema.sql).",
        "bn": "রক্তদাতা সংরক্ষণ এখনো সেট করা হয়নি। Supabase-এ donors টেবিলের SQL "
        "চালান (schema.sql দেখুন)।",
    },

    # ---- home ------------------------------------------------------------ #
    "home.hero_title": {
        "en": "Your AI Companion for Motherhood",
        "bn": "মাতৃত্বের পথে আপনার AI সঙ্গী",
    },
    "home.hero_sub": {
        "en": "Bangla voice care, pregnancy guidance and emergency support — "
        "made for every mother.",
        "bn": "বাংলায় ভয়েস সেবা, গর্ভকালীন পরামর্শ এবং জরুরি সহায়তা — "
        "প্রতিটি মায়ের জন্য।",
    },
    "home.cta_voice": {"en": "🎙️ Talk to Mago", "bn": "🎙️ মাগোর সাথে কথা বলুন"},
    "home.cta_doctor": {"en": "🩺 Ask Doctor AI", "bn": "🩺 ডাক্তার AI কে জিজ্ঞাসা করুন"},
    "home.cta_donor": {"en": "🩸 Become a Donor", "bn": "🩸 রক্তদাতা হোন"},
    "home.features_title": {"en": "What Mago-AI can do", "bn": "মাগো-AI যা করতে পারে"},
    "home.quick_title": {"en": "Quick access", "bn": "দ্রুত প্রবেশ"},

    # ---- wellness (tips / motivation / recommendations) ------------------ #
    "wellness.recommend": {
        "en": "🧠 Personalised Recommendations",
        "bn": "🧠 ব্যক্তিগত পরামর্শ",
    },
    "wellness.recommend_generic": {
        "en": "🧠 Recommendations for you",
        "bn": "🧠 আপনার জন্য পরামর্শ",
    },
    "wellness.for_week": {"en": "For week", "bn": "সপ্তাহের জন্য"},
    "wellness.set_week": {
        "en": "Select your pregnancy week to personalise:",
        "bn": "ব্যক্তিগত পরামর্শের জন্য আপনার গর্ভের সপ্তাহ নির্বাচন করুন:",
    },
    "wellness.tip": {"en": "❤️ Daily Health Tip", "bn": "❤️ আজকের স্বাস্থ্য পরামর্শ"},
    "wellness.motivation": {"en": "🌤️ Daily Motivation", "bn": "🌤️ আজকের অনুপ্রেরণা"},
    "wellness.refresh": {"en": "🔄 New tip", "bn": "🔄 নতুন পরামর্শ"},
    "wellness.login_hint": {
        "en": "Log in so Mago can tailor these to your pregnancy week.",
        "bn": "লগ ইন করুন যাতে মাগো আপনার গর্ভের সপ্তাহ অনুযায়ী এগুলো সাজাতে পারে।",
    },

    # ---- voicecare ------------------------------------------------------- #
    "voice.title": {"en": "🎙️ Mago VoiceCare", "bn": "🎙️ মাগো ভয়েসকেয়ার"},
    "voice.subtitle": {
        "en": "Speak in Bangla and Mago will answer in Bangla — by voice.",
        "bn": "বাংলায় কথা বলুন, মাগো বাংলায় কণ্ঠে উত্তর দেবে।",
    },
    "voice.record_hint": {
        "en": "Tap the microphone, ask your question, then tap again to stop.",
        "bn": "মাইক্রোফোনে চাপ দিন, প্রশ্ন বলুন, তারপর থামাতে আবার চাপ দিন।",
    },
    "voice.start": {"en": "🎤 Start", "bn": "🎤 শুরু"},
    "voice.stop": {"en": "⏹️ Stop", "bn": "⏹️ থামুন"},
    "voice.transcription": {"en": "What you said", "bn": "আপনি যা বললেন"},
    "voice.no_audio": {
        "en": "No audio recorded yet. Use the microphone above.",
        "bn": "এখনো কোনো রেকর্ডিং নেই। উপরের মাইক্রোফোন ব্যবহার করুন।",
    },
    "voice.no_mic": {
        "en": "Microphone recorder unavailable. Type your question instead.",
        "bn": "মাইক্রোফোন রেকর্ডার পাওয়া যায়নি। পরিবর্তে প্রশ্ন লিখুন।",
    },
    "voice.no_stt": {
        "en": "Voice recognition isn't ready (faster-whisper not installed). "
        "Type your question below instead.",
        "bn": "ভয়েস শনাক্তকরণ প্রস্তুত নয় (faster-whisper ইনস্টল করা নেই)। "
        "পরিবর্তে নিচে প্রশ্ন লিখুন।",
    },
    "voice.fallback_input": {"en": "Type your question", "bn": "আপনার প্রশ্ন লিখুন"},

    # ---- doctor ---------------------------------------------------------- #
    "doctor.title": {"en": "🩺 Mago Doctor AI", "bn": "🩺 মাগো ডাক্তার AI"},
    "doctor.subtitle": {
        "en": "An empathetic maternal & newborn health assistant. Ask anything.",
        "bn": "একজন সহানুভূতিশীল মা ও নবজাতক স্বাস্থ্য সহকারী। যেকোনো কিছু জিজ্ঞাসা করুন।",
    },
    "doctor.placeholder": {
        "en": "e.g. I have back pain in my 7th month, what should I do?",
        "bn": "যেমন: ৭ মাসে আমার পিঠে ব্যথা, আমি কী করব?",
    },
    "doctor.starter_title": {"en": "Common questions", "bn": "সাধারণ প্রশ্ন"},

    # ---- riskscan -------------------------------------------------------- #
    "risk.title": {"en": "🚦 Mago RiskScan", "bn": "🚦 মাগো ঝুঁকি যাচাই"},
    "risk.subtitle": {
        "en": "A quick rule-based check of maternal warning signs.",
        "bn": "মাতৃস্বাস্থ্যের সতর্ক চিহ্নের দ্রুত যাচাই।",
    },
    "risk.bp_sys": {"en": "Systolic BP (upper)", "bn": "সিস্টোলিক প্রেশার (উপরের)"},
    "risk.bp_dia": {"en": "Diastolic BP (lower)", "bn": "ডায়াস্টোলিক প্রেশার (নিচের)"},
    "risk.glucose": {"en": "Blood Glucose (mmol/L)", "bn": "রক্তের সুগার (mmol/L)"},
    "risk.week": {"en": "Pregnancy Week", "bn": "গর্ভের সপ্তাহ"},
    "risk.weight_gain": {"en": "Total Weight Gain (kg)", "bn": "মোট ওজন বৃদ্ধি (কেজি)"},
    "risk.fetal": {"en": "Fetal Movements (per 2 hours)", "bn": "ভ্রূণের নড়াচড়া (২ ঘণ্টায়)"},
    "risk.assess": {"en": "Assess Risk", "bn": "ঝুঁকি যাচাই করুন"},
    "risk.result": {"en": "Assessment Result", "bn": "যাচাইয়ের ফলাফল"},
    "risk.explanation": {"en": "Why", "bn": "কারণ"},
    "risk.why": {"en": "Why this result?", "bn": "এই ফলাফল কেন?"},
    "risk.overall": {"en": "Overall Risk", "bn": "সামগ্রিক ঝুঁকি"},
    "risk.action": {"en": "Recommended action", "bn": "করণীয়"},
    "risk.followup": {"en": "Suggested follow-up", "bn": "পরবর্তী পদক্ষেপ"},
    "risk.low": {"en": "Low Risk", "bn": "কম ঝুঁকি"},
    "risk.moderate": {"en": "Moderate Risk", "bn": "মাঝারি ঝুঁকি"},
    "risk.high": {"en": "High Risk", "bn": "উচ্চ ঝুঁকি"},

    # ---- alert ----------------------------------------------------------- #
    "alert.title": {"en": "🚨 Mago Alert", "bn": "🚨 মাগো সতর্কতা"},
    "alert.subtitle": {
        "en": "Tick any sign you have right now.",
        "bn": "এখন আপনার যে লক্ষণ আছে তাতে টিক দিন।",
    },
    "alert.check": {"en": "Check Danger Signs", "bn": "বিপদ চিহ্ন যাচাই করুন"},
    "alert.safe": {
        "en": "No critical danger signs selected. Stay alert and keep your "
        "routine check-ups.",
        "bn": "কোনো জরুরি বিপদ চিহ্ন নেই। সতর্ক থাকুন এবং নিয়মিত চেক-আপ চালিয়ে যান।",
    },
    "alert.danger": {
        "en": "⚠️ EMERGENCY: These can be serious. Go to the nearest hospital "
        "right now or call for help.",
        "bn": "⚠️ জরুরি: এগুলো গুরুতর হতে পারে। এখনই নিকটস্থ হাসপাতালে যান বা "
        "সাহায্যের জন্য কল করুন।",
    },
    "alert.login_for_alert": {
        "en": "Log in or register so Mago can email your family and show your "
        "nearest hospital automatically in an emergency.",
        "bn": "লগ ইন বা নিবন্ধন করুন যাতে জরুরি অবস্থায় মাগো স্বয়ংক্রিয়ভাবে আপনার "
        "পরিবারকে ইমেইল পাঠাতে ও নিকটস্থ হাসপাতাল দেখাতে পারে।",
    },
    "emergency.no_contacts": {
        "en": "No family email contacts are saved on your profile. Add one in "
        "your registration to enable automatic alerts.",
        "bn": "আপনার প্রোফাইলে পরিবারের কোনো ইমেইল সংরক্ষিত নেই। স্বয়ংক্রিয় সতর্কতার "
        "জন্য নিবন্ধনে একটি যোগ করুন।",
    },
    "emergency.event": {"en": "Danger signs reported", "bn": "বিপদ চিহ্ন জানানো হয়েছে"},

    # ---- referral -------------------------------------------------------- #
    "referral.title": {"en": "🏥 Mago Referral", "bn": "🏥 মাগো রেফারেল"},
    "referral.subtitle": {
        "en": "Find the nearest healthcare facility for emergencies.",
        "bn": "জরুরি অবস্থার জন্য নিকটস্থ স্বাস্থ্যসেবা কেন্দ্র খুঁজুন।",
    },
    "referral.division": {"en": "Division", "bn": "বিভাগ"},
    "referral.district": {"en": "District", "bn": "জেলা"},
    "referral.hospital": {"en": "District Hospital", "bn": "জেলা হাসপাতাল"},
    "referral.upazila": {"en": "Upazila Health Complex", "bn": "উপজেলা স্বাস্থ্য কমপ্লেক্স"},
    "referral.phone": {"en": "Phone", "bn": "ফোন"},
    "referral.national": {"en": "National Emergency", "bn": "জাতীয় জরুরি সেবা"},
    "referral.place": {"en": "Your area / place", "bn": "আপনার এলাকা / স্থান"},
    "referral.place_hint": {
        "en": "e.g. Savar, Mirzapur, Teknaf…",
        "bn": "যেমন: সাভার, মির্জাপুর, টেকনাফ…",
    },
    "referral.nearest": {"en": "Nearest facility", "bn": "নিকটস্থ কেন্দ্র"},
    "referral.all_in": {"en": "All facilities in", "bn": "সব কেন্দ্র —"},

    # ---- timeline -------------------------------------------------------- #
    "timeline.title": {"en": "📅 Mago Timeline", "bn": "📅 মাগো টাইমলাইন"},
    "timeline.subtitle": {
        "en": "Track your pregnancy week by week.",
        "bn": "সপ্তাহে সপ্তাহে আপনার গর্ভাবস্থা দেখুন।",
    },
    "timeline.select_week": {"en": "Your pregnancy week", "bn": "আপনার গর্ভের সপ্তাহ"},
    "timeline.trimester": {"en": "Trimester", "bn": "ত্রৈমাসিক"},
    "timeline.baby": {"en": "Baby development", "bn": "শিশুর বিকাশ"},
    "timeline.mother": {"en": "Mother's changes", "bn": "মায়ের পরিবর্তন"},
    "timeline.advice": {"en": "Weekly advice", "bn": "সাপ্তাহিক পরামর্শ"},
    "timeline.nutrition": {"en": "Nutrition tip", "bn": "পুষ্টি পরামর্শ"},

    # ---- nutrition ------------------------------------------------------- #
    "nutrition.title": {"en": "🍎 Mago Nutrition", "bn": "🍎 মাগো পুষ্টি"},
    "nutrition.subtitle": {
        "en": "Affordable, local foods for a healthy pregnancy.",
        "bn": "সুস্থ গর্ভাবস্থার জন্য সাশ্রয়ী, স্থানীয় খাবার।",
    },
    "nutrition.iron": {"en": "Iron-rich foods", "bn": "আয়রন সমৃদ্ধ খাবার"},
    "nutrition.protein": {"en": "Protein", "bn": "প্রোটিন"},
    "nutrition.calcium": {"en": "Calcium", "bn": "ক্যালসিয়াম"},
    "nutrition.water": {"en": "Water intake", "bn": "পানি পান"},
    "nutrition.avoid": {"en": "Foods to avoid", "bn": "এড়িয়ে চলুন"},

    # ---- babycare -------------------------------------------------------- #
    "baby.title": {"en": "🤱 Mago BabyCare", "bn": "🤱 মাগো শিশুসেবা"},
    "baby.subtitle": {
        "en": "Simple, trusted newborn care for the first months.",
        "bn": "প্রথম মাসগুলোর জন্য সহজ, নির্ভরযোগ্য নবজাতক সেবা।",
    },

    # ---- learn ----------------------------------------------------------- #
    "learn.title": {"en": "📖 Mago Learn", "bn": "📖 মাগো শিখুন"},
    "learn.subtitle": {
        "en": "A small library of maternal & child health knowledge.",
        "bn": "মা ও শিশু স্বাস্থ্য জ্ঞানের একটি ছোট লাইব্রেরি।",
    },
    "learn.glossary": {"en": "Medical terms made simple", "bn": "সহজ ভাষায় মেডিকেল শব্দ"},
    "learn.glossary_hint": {
        "en": "Common health words explained in plain language.",
        "bn": "সাধারণ স্বাস্থ্য শব্দ সহজ ভাষায় বোঝানো হয়েছে।",
    },

    # ---- about ----------------------------------------------------------- #
    "about.title": {"en": "❤️ About Mago-AI", "bn": "❤️ মাগো-AI সম্পর্কে"},
    "about.intro": {
        "en": "Mago-AI is a caring AI companion for motherhood — bringing "
        "pregnancy guidance, newborn care, risk screening and emergency support "
        "together in one simple, free app, in your own language and even by voice.",
        "bn": "মাগো-AI মাতৃত্বের পথে একজন যত্নশীল AI সঙ্গী — গর্ভকালীন পরামর্শ, "
        "নবজাতক সেবা, ঝুঁকি যাচাই এবং জরুরি সহায়তা একটি সহজ, বিনামূল্যের অ্যাপে, "
        "আপনার নিজের ভাষায়, এমনকি কণ্ঠেও।",
    },
    "about.mission_title": {"en": "🎯 Our Mission", "bn": "🎯 আমাদের লক্ষ্য"},
    "about.mission": {
        "en": "To bring trustworthy maternal and newborn healthcare guidance to "
        "every Bangladeshi mother — in her own language, by voice, even with "
        "low literacy or limited connectivity.",
        "bn": "প্রতিটি বাংলাদেশি মায়ের কাছে নির্ভরযোগ্য মা ও নবজাতক স্বাস্থ্য পরামর্শ "
        "পৌঁছে দেওয়া — তার নিজের ভাষায়, কণ্ঠে, এমনকি কম শিক্ষা বা সীমিত "
        "ইন্টারনেট থাকলেও।",
    },
    "about.offer_title": {"en": "✨ What Mago-AI offers", "bn": "✨ মাগো-AI যা দেয়"},
    "about.who_title": {"en": "👩 Who it's for", "bn": "👩 যাদের জন্য"},
    "about.who": {
        "en": "Expecting and new mothers, families in rural and remote areas, "
        "low-literacy users, and the community health workers who support them.",
        "bn": "গর্ভবতী ও নতুন মা, গ্রামীণ ও প্রত্যন্ত এলাকার পরিবার, কম শিক্ষিত "
        "ব্যবহারকারী, এবং তাদের সহায়তাকারী কমিউনিটি স্বাস্থ্যকর্মীগণ।",
    },
    "about.why_title": {"en": "🌱 Why it matters", "bn": "🌱 কেন গুরুত্বপূর্ণ"},
    "about.why": {
        "en": "Many mothers face serious risks simply because timely, "
        "understandable health information is hard to reach. Mago-AI puts gentle, "
        "reliable guidance in every mother's hand — helping families act early "
        "and reach care in time.",
        "bn": "অনেক মা শুধু সময়মতো ও সহজবোধ্য স্বাস্থ্য তথ্যের অভাবে গুরুতর ঝুঁকিতে "
        "পড়েন। মাগো-AI প্রতিটি মায়ের হাতে সহজ, নির্ভরযোগ্য পরামর্শ তুলে দেয় — "
        "যাতে পরিবার আগেভাগে পদক্ষেপ নিতে ও সময়মতো সেবা পেতে পারে।",
    },
    "about.note_title": {"en": "🤝 A gentle reminder", "bn": "🤝 একটি বিনীত স্মরণ"},
    "about.note": {
        "en": "Mago-AI supports and informs — it does not replace your doctor. "
        "Always reach a qualified health worker or hospital for diagnosis, "
        "treatment, and any emergency.",
        "bn": "মাগো-AI সহায়তা ও তথ্য দেয় — এটি আপনার ডাক্তারের বিকল্প নয়। রোগ "
        "নির্ণয়, চিকিৎসা ও যেকোনো জরুরি অবস্থায় সবসময় একজন যোগ্য স্বাস্থ্যকর্মী বা "
        "হাসপাতালের সাথে যোগাযোগ করুন।",
    },

    # ---- disclaimer (footer) -------------------------------------------- #
    "footer.disclaimer": {
        "en": "This application provides educational guidance only and is not a "
        "substitute for professional medical advice. In emergencies, "
        "immediately contact your nearest healthcare provider.",
        "bn": "এই অ্যাপটি শুধুমাত্র শিক্ষামূলক পরামর্শ প্রদান করে এবং পেশাদার "
        "চিকিৎসা পরামর্শের বিকল্প নয়। জরুরি অবস্থায় অবিলম্বে আপনার নিকটস্থ "
        "স্বাস্থ্যসেবা কেন্দ্রে যোগাযোগ করুন।",
    },
    "footer.emergency": {
        "en": "National Emergency: 999  |  Health Line: 16263",
        "bn": "জাতীয় জরুরি সেবা: ৯৯৯  |  স্বাস্থ্য বাতায়ন: ১৬২৬৩",
    },
}


def get_lang() -> str:
    """Return the currently active language code, defaulting to English."""
    return st.session_state.get("lang", DEFAULT_LANG)


def set_lang(lang: str) -> None:
    """Persist the active language in session state."""
    if lang in (LANG_EN, LANG_BN):
        st.session_state["lang"] = lang


def t(key: str, lang: str | None = None) -> str:
    """Translate ``key`` into the active (or given) language.

    Args:
        key: Dotted translation key, e.g. ``"nav.home"``.
        lang: Optional explicit language override.

    Returns:
        The translated string, or the key itself if it is unknown.
    """
    language = lang or get_lang()
    entry = TRANSLATIONS.get(key)
    if entry is None:
        return key
    return entry.get(language) or entry.get(DEFAULT_LANG) or key


def is_bangla(lang: str | None = None) -> bool:
    """Return True when the active language is Bangla."""
    return (lang or get_lang()) == LANG_BN
