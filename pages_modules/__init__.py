"""Page render modules for Mago-AI.

Each module exposes a single ``render()`` function that draws one feature page.
The router in ``app.py`` maps a page id to the matching ``render`` callable.
"""

from . import (  # noqa: F401
    about,
    account,
    admin,
    alert,
    babycare,
    blood,
    doctor,
    home,
    learn,
    nutrition,
    portal,
    referral,
    riskscan,
    timeline,
    voicecare,
)

# page id -> render function, consumed by the router.
PAGE_RENDERERS = {
    "home": home.render,
    "account": account.render,
    "portal": portal.render,
    "voicecare": voicecare.render,
    "doctor": doctor.render,
    "riskscan": riskscan.render,
    "alert": alert.render,
    "referral": referral.render,
    "timeline": timeline.render,
    "nutrition": nutrition.render,
    "babycare": babycare.render,
    "learn": learn.render,
    "blood": blood.render,
    "admin": admin.render,
    "about": about.render,
}
