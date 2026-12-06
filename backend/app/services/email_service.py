import logging
import smtplib
from email.message import EmailMessage

from app.core.config import get_settings

logger = logging.getLogger(__name__)


def send_password_reset_email(recipient_email: str, reset_token: str) -> bool:
    """
    Send a password reset email if SMTP credentials are configured.
    Returns True if sent, False if email delivery is not configured.
    """
    settings = get_settings()
    if not settings.is_smtp_configured:
        logger.info("SMTP is not configured; skipping password reset email dispatch.")
        return False

    reset_url = f"{settings.FRONTEND_URL.rstrip('/')}/reset-password?token={reset_token}"
    sender = settings.SMTP_FROM_EMAIL or settings.SMTP_USER

    message = EmailMessage()
    message["Subject"] = "Reset your SkillSwap AI password"
    message["From"] = sender
    message["To"] = recipient_email
    message.set_content(
        "Hello,\n\n"
        "We received a request to reset your SkillSwap AI password.\n"
        f"Use the link below within {settings.PASSWORD_RESET_EXPIRE_MINUTES} minutes:\n\n"
        f"{reset_url}\n\n"
        "If you did not request this, you can safely ignore this email.\n"
    )

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(message)
        return True
    except Exception as exc:
        logger.error("Failed to send password reset email: %s", exc)
        return False
