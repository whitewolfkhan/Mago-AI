"""
services/email_service.py
=========================

Family emergency-email service for Mago-AI.

When a serious problem is detected for a registered patient, an alert email is
sent to her family/emergency contacts via Gmail SMTP.

Graceful degradation: if ``EMAIL_USER`` / ``EMAIL_PASS`` are not configured, the
service **simulates** the send — it builds the full message and returns it so the
UI can display "would-send" details and the alert is still logged. This keeps the
demo working with zero paid services.
"""

from __future__ import annotations

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dataclasses import dataclass
from typing import List

import config
from utils.logger import get_logger

log = get_logger(__name__)


@dataclass
class EmailResult:
    """Outcome of an emergency-email attempt."""

    delivered: bool          # True if a real email was sent
    simulated: bool          # True if no SMTP configured (preview only)
    recipients: List[str]
    subject: str
    body: str
    error: str | None = None


def build_alert_message(
    patient_name: str, reason: str, action: str, facility: str | None = None
) -> tuple[str, str]:
    """Compose the subject and body of a family emergency email.

    Args:
        patient_name: The patient's name.
        reason: Short description of the danger sign / problem.
        action: Recommended action.
        facility: Optional nearest facility line.

    Returns:
        ``(subject, body)``.
    """
    subject = f"🚨 Mago-AI Emergency Alert for {patient_name}"
    facility_line = f"\nNearest facility: {facility}" if facility else ""
    body = (
        f"This is an automated emergency alert from Mago-AI.\n\n"
        f"Patient: {patient_name}\n"
        f"Concern: {reason}\n\n"
        f"Recommended action: {action}{facility_line}\n\n"
        f"Please contact {patient_name} immediately and help her reach care.\n"
        f"National Emergency: 999  |  Health Line: 16263\n\n"
        f"— Mago-AI (মাগো-AI)\n"
        f"This message is for support only and is not a medical diagnosis."
    )
    return subject, body


def send_emergency_email(recipients: List[str], subject: str, body: str) -> EmailResult:
    """Send (or simulate) an emergency email to family contacts.

    Args:
        recipients: List of recipient email addresses.
        subject: Email subject.
        body: Plain-text email body.

    Returns:
        An :class:`EmailResult` describing what happened.
    """
    recipients = [r.strip() for r in recipients if r and r.strip()]

    # No recipients — nothing to do, but still surface the message.
    if not recipients:
        return EmailResult(
            delivered=False,
            simulated=True,
            recipients=[],
            subject=subject,
            body=body,
            error="no_recipients",
        )

    # No SMTP credentials — simulate.
    if not config.has_email():
        log.info("Email not configured; simulating alert to %s", recipients)
        return EmailResult(
            delivered=False,
            simulated=True,
            recipients=recipients,
            subject=subject,
            body=body,
        )

    # Real send via Gmail SMTP.
    try:
        user = config.get_email_user()
        password = config.get_email_pass()
        from_name = config.get_email_from_name()

        msg = MIMEMultipart()
        msg["From"] = f"{from_name} <{user}>"
        msg["To"] = ", ".join(recipients)
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain", "utf-8"))

        with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=20) as server:
            server.starttls()
            server.login(user, password)
            server.sendmail(user, recipients, msg.as_string())

        log.info("Emergency email sent to %s", recipients)
        return EmailResult(
            delivered=True,
            simulated=False,
            recipients=recipients,
            subject=subject,
            body=body,
        )
    except Exception as exc:  # pragma: no cover - network/runtime guard
        log.error("Email send failed: %s", exc)
        return EmailResult(
            delivered=False,
            simulated=False,
            recipients=recipients,
            subject=subject,
            body=body,
            error=str(exc)[:200],
        )
