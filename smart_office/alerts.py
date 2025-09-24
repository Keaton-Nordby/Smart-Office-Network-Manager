from __future__ import annotations

import smtplib
from email.message import EmailMessage
from pathlib import Path
from typing import Optional

from . import config


def _try_send_email(subject: str, body: str) -> bool:
    if not (config.SMTP_HOST and config.ALERT_EMAIL_FROM and config.ALERT_EMAIL_TO):
        return False
    msg = EmailMessage()
    msg["From"] = config.ALERT_EMAIL_FROM
    msg["To"] = config.ALERT_EMAIL_TO
    msg["Subject"] = subject
    msg.set_content(body)
    try:
        with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=10) as s:
            if config.SMTP_USER and config.SMTP_PASS:
                s.starttls()
                s.login(config.SMTP_USER, config.SMTP_PASS)
            s.send_message(msg)
        return True
    except Exception:
        return False


def _fallback_write(subject: str, body: str) -> None:
    line = f"{subject} :: {body}\n"
    path: Path = config.ALERT_FALLBACK_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(line)


def send_alert(subject: str, body: str) -> None:
    sent = _try_send_email(subject, body)
    if not sent:
        _fallback_write(subject, body)


