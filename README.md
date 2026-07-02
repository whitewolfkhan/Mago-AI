---
title: Mago AI
emoji: 🤰
colorFrom: pink
colorTo: green
sdk: streamlit
sdk_version: 1.40.0
app_file: app.py
pinned: true
license: mit
short_description: Bilingual AI maternal & newborn care companion for Bangladesh
---

# 🤰 Mago-AI · মাগো-AI

> **Smart Care for Moms, Better Tomorrows** — মায়ের জন্য স্মার্ট সেবা, সুন্দর আগামী

Mago-AI is an **AI-powered maternal and neonatal healthcare companion** built for
rural Bangladeshi mothers, low-literacy users and community health workers. It
brings pregnancy guidance, newborn care, risk screening, emergency referral and
a personal health record together in one free, open-source web app — in the
user's own language, **by voice or text**, with a fully **bilingual (বাংলা /
English)** interface and a **light / dark** theme.

<p align="center">
  <img src="assets/logo.png" alt="Mago-AI logo" width="220"/>
</p>

---

## ✨ Highlights

- 🎙️ **Bangla voice-to-voice assistant** — speak, and Mago answers back in Bangla
- 🩺 **Empathetic AI health assistant** that asks smart follow-up questions
- 🧾 **One-click AI health summary** for referrals
- 🚦 **Transparent, rule-based risk screening** with a clear "why" breakdown
- 👩 **Patient portal** with a personal health record and auto-advancing timeline
- 🩸 **Community blood-donor network** (register + search)
- 🏥 **Nationwide referral directory** — all 64 districts
- 📧 **Automatic family email alerts** on high-risk events
- 🛡️ **Admin dashboard** with analytics and a live activity monitor

---

## 🧩 Features in detail

### AI & conversation
| Feature | Description |
|---|---|
| **VoiceCare** | Microphone → Whisper speech-to-text → Gemini → Bangla response → gTTS → auto-played audio. Falls back to text if a mic isn't available. |
| **Doctor AI** | Empathetic gynaecologist / paediatrician assistant. Replies in **Bangla for Bangla or Banglish** input and **English for English** input — independent of the UI language. Asks clarifying follow-up questions for vague symptoms (agentic behaviour) and explains medical terms in plain language. |
| **AI Health Summary** | Generates a structured referral report (Summary · Notable findings · Possible concerns · Recommendation) from the patient's profile, vitals, symptoms and trend. Printable and downloadable. |

### Clinical tools
| Feature | Description |
|---|---|
| **RiskScan** | Rule-based maternal risk engine (blood pressure, glucose, pregnancy week, weight gain, fetal movement) with a Plotly gauge, a checkmark **"why this result"** breakdown and an overall verdict (🟢 / 🟡 / 🔴). |
| **Alert** | Danger-sign checklist that raises a clear emergency banner. |
| **Timeline** | Week-by-week pregnancy guide (baby development, mother's changes, advice, nutrition). |
| **Nutrition** | Localized, affordable nutrition guidance for Bangladesh. |
| **BabyCare** | Trusted newborn-care topics (breastfeeding, bathing, cord care, sleep, vaccination, fever). |
| **Learn** | Searchable health library plus a **plain-language medical glossary** for low-literacy users. |

### Location & community
| Feature | Description |
|---|---|
| **Referral** | Complete directory of all **64 districts** with district hospitals and upazila health complexes, place-based nearest-facility suggestion, and tap-to-call numbers. |
| **Blood Donor** | Open donor registration (name, blood type, phone, district) and a search that filters donors by blood type and district with tap-to-call. |

### Patient care system
| Feature | Description |
|---|---|
| **Registration & login** | Phone number + 4-digit PIN. Captures district, upazila (dependent dropdown) and family emergency contacts. |
| **Care Portal** | A personal dashboard: profile, time-to-time vitals check-ins, automatic risk assessment, trend charts and history. |
| **Health Timeline** | A chronological, auto-built record of the mother's journey (registered, check-ins, risk levels, referrals, AI questions). |
| **Auto pregnancy week** | The week advances on its own as real time passes — no manual updates needed. |
| **Family email alerts** | A high-risk check-in automatically emails the registered family contacts. |
| **Wellness** | Week-aware personalized recommendations, a daily health tip and a daily motivational message. |

### Administration
| Feature | Description |
|---|---|
| **Admin Dashboard** | Password-protected. KPIs, analytics charts, a patient list, the blood-donor list, an emergency-alert log and a live in-session activity monitor. |

---

## 🏗️ Architecture

```
mago-ai/
├── app.py                  # Entry point: page config, sidebar nav, router, footer
├── config.py               # Settings, theme palette, secret resolution
├── constants.py            # Bilingual static data (nav, features, danger signs…)
├── referral_data.py        # 64-district hospital + upazila directory
├── timeline_data.py        # Week-by-week pregnancy knowledge
├── wellness_data.py        # Tips, motivation, week recommendations
├── glossary_data.py        # Plain-language medical glossary
│
├── services/               # Backend service layer
│   ├── ai_service.py       #   Google Gemini wrapper, prompts, summaries
│   ├── stt_service.py      #   faster-whisper speech-to-text
│   ├── tts_service.py      #   gTTS Bengali text-to-speech
│   ├── risk_engine.py      #   Rule-based clinical decision engine
│   ├── db_service.py       #   Supabase (PostgreSQL) with SQLite fallback
│   ├── email_service.py    #   Family emergency email (SMTP)
│   └── wellness_service.py #   Tip / motivation / recommendation selection
│
├── pages_modules/          # One render() per page
│   ├── home  account  portal  voicecare  doctor  riskscan
│   ├── alert  referral  timeline  nutrition  babycare
│   ├── learn  blood  admin  about
│   └── __init__.py         #   PAGE_RENDERERS registry
│
├── utils/                  # Shared helpers
│   ├── i18n.py             #   Bilingual translation layer (t(key))
│   ├── ui.py               #   Reusable UI building blocks + theme injection
│   ├── wellness_ui.py      #   Wellness card renderers
│   ├── preg.py             #   Auto pregnancy-week calculation
│   ├── session.py          #   Session / auth / activity helpers
│   └── logger.py           #   Configured logger
│
├── assets/
│   ├── logo.png
│   └── style.css           # Responsive medical theme (light + dark)
│
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
│
├── schema.sql              # Supabase table definitions
├── requirements.txt
├── packages.txt            # System packages for deployment (ffmpeg, libsndfile)
├── .env.example
└── README.md
```

**VoiceCare pipeline**

```
🎤 Microphone → Whisper STT → Gemini AI → Bangla response → gTTS → 🔊 Auto-play
```

---

## 🛠️ Technology

| Layer | Technology |
|---|---|
| Frontend | Streamlit + custom CSS (responsive, light/dark) |
| Backend | Python 3.11+, modular OOP service layer |
| AI | Google Gemini (`google-genai`) |
| Speech-to-Text | faster-whisper (open-source Whisper) |
| Text-to-Speech | gTTS (Bengali) |
| Database | Supabase / PostgreSQL — automatic SQLite fallback |
| Email | SMTP (Gmail app password) |
| Charts | Plotly |
| Data | Pandas, NumPy |

All dependencies are free and open-source.

---

## 🚀 Getting started

### 1. Clone and install

```bash
git clone <your-repo-url>
cd mago-ai
pip install -r requirements.txt
```

> For the voice feature, `faster-whisper` needs **ffmpeg** on the system. On
> Linux it is installed automatically via `packages.txt`; on Windows install it
> from <https://ffmpeg.org/download.html>. If Whisper is unavailable, VoiceCare
> automatically falls back to a text box, so the app still works end-to-end.

### 2. Configure secrets

Copy `.env.example` to `.env` and fill in your keys (or use
`.streamlit/secrets.toml`):

```env
GEMINI_API_KEY=your-google-gemini-api-key      # required for AI features
SUPABASE_URL=https://your-project.supabase.co  # optional (SQLite fallback)
SUPABASE_KEY=your-supabase-service-key
ADMIN_PASSWORD=change-me                        # admin dashboard
EMAIL_USER=you@gmail.com                         # optional (alerts simulated if blank)
EMAIL_PASS=your-gmail-app-password
```

Get a free Gemini key at <https://aistudio.google.com/app/apikey>.

> The app **runs without any keys** — AI features show a friendly message asking
> for a key, and patient data falls back to a local SQLite file.

### 3. Set up the database (optional, for cloud persistence)

If you use Supabase, open the project's **SQL Editor** and run
[`schema.sql`](schema.sql) to create the `patients`, `contacts`, `checkins`,
`alerts`, `donors` and `events` tables. Without Supabase, the app uses a local
SQLite database automatically.

### 4. Run

```bash
streamlit run app.py
```

The app opens at <http://localhost:8501>.

---

## ☁️ Deployment

### Hugging Face Spaces

1. Create a **Streamlit** Space and upload this repository. The YAML header in
   this README configures the Space automatically (`sdk: streamlit`,
   `app_file: app.py`).
2. Add your secrets under **Settings → Variables and secrets**
   (`GEMINI_API_KEY`, `SUPABASE_URL`, `SUPABASE_KEY`, `ADMIN_PASSWORD`,
   `EMAIL_USER`, `EMAIL_PASS`).
3. The Space builds from `requirements.txt` + `packages.txt` and launches.

### Streamlit Community Cloud

1. Push the repository to GitHub.
2. On <https://share.streamlit.io>, create a new app pointing at `app.py`.
3. Add the same secrets under **Advanced settings → Secrets**.

No Docker and no local installation are required after cloning.

---

## ⚙️ Configuration reference

| Variable | Purpose | Default |
|---|---|---|
| `GEMINI_API_KEY` | Google Gemini API key (AI features) | — |
| `SUPABASE_URL` / `SUPABASE_KEY` | Cloud database | SQLite fallback |
| `ADMIN_PASSWORD` | Admin dashboard password | `change-me` |
| `EMAIL_USER` / `EMAIL_PASS` | Gmail SMTP for family alerts | simulated |
| `WHISPER_MODEL_SIZE` | Whisper model (`base` / `small` / `medium`) | `small` |

---

## 🛡️ Medical disclaimer

> Mago-AI provides **educational guidance only** and is **not a substitute for
> professional medical advice, diagnosis or treatment**. In an emergency,
> immediately contact your nearest healthcare provider.
> **National Emergency: 999 · Health Line: 16263.**

The referral phone numbers in this MVP are illustrative sample values.

---

## 🔭 Roadmap

- Offline-first PWA mode for low-connectivity areas
- Verified facility directory via national open health data
- SMS / IVR fallback for feature phones
- Personalized reminders (antenatal visits, vaccination schedule)
- On-device Bangla TTS for full offline voice
- Clinician review workflow for all medical content

---

## 📄 License

Released under the **MIT License**. Built entirely with free and open-source
technologies.
