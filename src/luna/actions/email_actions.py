"""Email actions for Luna."""

import smtplib
from email.message import EmailMessage

import structlog

from luna.actions.registry import register_action
from luna.config import get_settings
from luna.lam_client.schema import ToolParameter, ToolParameterType
from luna.service.permissions import Permission, RiskLevel

logger = structlog.get_logger(__name__)


@register_action(
    name="send_email",
    description="Send an email (requires configuration and confirmation)",
    parameters=[
        ToolParameter(
            name="to_email",
            type=ToolParameterType.STRING,
            description="Recipient email address",
            required=True,
        ),
        ToolParameter(
            name="subject",
            type=ToolParameterType.STRING,
            description="Email subject",
            required=True,
        ),
        ToolParameter(
            name="body",
            type=ToolParameterType.STRING,
            description="Email body",
            required=True,
        ),
    ],
    permission=Permission.EMAIL_SEND,
    risk_level=RiskLevel.HIGH,
)
def send_email(to_email: str, subject: str, body: str) -> str:
    """
    Send an email.

    Args:
        to_email: Recipient email
        subject: Email subject
        body: Email body

    Returns:
        Success message
    """
    settings = get_settings()

    if not settings.email_enabled:
        return "Email functionality is disabled in configuration"

    if not settings.email_username or not settings.email_password:
        return "Email credentials not configured. Please set LUNA_EMAIL_USERNAME and LUNA_EMAIL_PASSWORD"

    logger.info("send_email", to=to_email, subject=subject)

    try:
        # Create message
        msg = EmailMessage()
        msg["From"] = f"{settings.email_from_name} <{settings.email_username}>"
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.set_content(body)

        # Connect and send
        with smtplib.SMTP(settings.email_smtp_server, settings.email_smtp_port) as smtp:
            smtp.starttls()
            smtp.login(settings.email_username, settings.email_password)
            smtp.send_message(msg)

        logger.info("email_sent_successfully", to=to_email)
        return f"Email sent successfully to {to_email}"

    except smtplib.SMTPAuthenticationError:
        logger.error("email_auth_failed")
        return "Email authentication failed. Please check your credentials."
    except Exception as e:
        logger.error("send_email_failed", error=str(e))
        raise

