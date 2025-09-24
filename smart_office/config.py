import os
from pathlib import Path


def get_env(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name)
    return value if value is not None else default


BASE_DIR = Path(os.getcwd())

DB_PATH = Path(get_env("SMARTOFFICE_DB_PATH", str(BASE_DIR / "smart_office.db")))

ALERT_EMAIL_FROM = get_env("SMARTOFFICE_ALERT_EMAIL_FROM", "")
ALERT_EMAIL_TO = get_env("SMARTOFFICE_ALERT_EMAIL_TO", "")
SMTP_HOST = get_env("SMARTOFFICE_SMTP_HOST", "")
SMTP_PORT = int(get_env("SMARTOFFICE_SMTP_PORT", "587"))
SMTP_USER = get_env("SMARTOFFICE_SMTP_USER", "")
SMTP_PASS = get_env("SMARTOFFICE_SMTP_PASS", "")

ALERT_FALLBACK_FILE = Path(
    get_env("SMARTOFFICE_ALERT_FALLBACK_FILE", str(BASE_DIR / "alerts" / "alerts.log"))
)

ALERT_FALLBACK_FILE.parent.mkdir(parents=True, exist_ok=True)

