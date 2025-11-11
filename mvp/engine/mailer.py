"""Email sending with SendGrid integration.

Supports both real SendGrid delivery and mock mode for testing.
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# Outbox for mock mode
OUTBOX = Path(__file__).resolve().parents[1] / "data" / "outbox"


def send_email(
    to: str,
    subject: str,
    body_html: str,
    from_email: Optional[str] = None,
    from_name: Optional[str] = None,
    reply_to: Optional[str] = None
) -> Dict[str, Any]:
    """
    Send email via SendGrid or mock mode

    Args:
        to: Recipient email address
        subject: Email subject
        body_html: HTML email body
        from_email: Sender email (defaults to env SENDGRID_FROM_EMAIL)
        from_name: Sender name (defaults to env SENDGRID_FROM_NAME)
        reply_to: Reply-to email (defaults to env SENDGRID_REPLY_TO)

    Returns:
        Dict with status and details
    """
    # Check if SendGrid is configured
    api_key = os.getenv("SENDGRID_API_KEY")
    use_sendgrid = api_key and api_key != "YOUR_SENDGRID_API_KEY_HERE"

    if use_sendgrid:
        return _send_via_sendgrid(to, subject, body_html, from_email, from_name, reply_to)
    else:
        logger.warning("SendGrid not configured, using mock mode")
        return _send_via_mock(to, subject, body_html)


def _send_via_sendgrid(
    to: str,
    subject: str,
    body_html: str,
    from_email: Optional[str],
    from_name: Optional[str],
    reply_to: Optional[str]
) -> Dict[str, Any]:
    """Send email via SendGrid API"""

    try:
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Mail, Email, To, Content, MailSettings, SandBoxMode

        # Get configuration from environment
        api_key = os.getenv("SENDGRID_API_KEY")
        from_email = from_email or os.getenv("SENDGRID_FROM_EMAIL", "noreply@example.com")
        from_name = from_name or os.getenv("SENDGRID_FROM_NAME", "DrPhish Security")
        reply_to = reply_to or os.getenv("SENDGRID_REPLY_TO")
        sandbox_mode = os.getenv("SENDGRID_SANDBOX_MODE", "false").lower() == "true"

        # Create SendGrid client
        sg = SendGridAPIClient(api_key)

        # Build email message
        message = Mail(
            from_email=Email(from_email, from_name),
            to_emails=To(to),
            subject=subject,
            html_content=Content("text/html", body_html)
        )

        # Add reply-to if configured
        if reply_to:
            message.reply_to = Email(reply_to)

        # Enable sandbox mode if configured
        if sandbox_mode:
            message.mail_settings = MailSettings()
            message.mail_settings.sandbox_mode = SandBoxMode(enable=True)
            logger.info(f"Sandbox mode enabled - email will be validated but not delivered")

        # Send email
        response = sg.send(message)

        logger.info(f"Email sent via SendGrid: {to} - Status: {response.status_code}")

        return {
            "ok": True,
            "method": "sendgrid",
            "sandbox_mode": sandbox_mode,
            "status_code": response.status_code,
            "message_id": response.headers.get("X-Message-Id"),
            "to": to,
            "subject": subject
        }

    except Exception as e:
        logger.error(f"SendGrid error: {e}")
        # Fallback to mock on error
        logger.warning("Falling back to mock mode due to SendGrid error")
        return _send_via_mock(to, subject, body_html, error=str(e))


def _send_via_mock(
    to: str,
    subject: str,
    body_html: str,
    error: Optional[str] = None
) -> Dict[str, Any]:
    """Mock email sending (writes to disk)"""

    OUTBOX.mkdir(parents=True, exist_ok=True)

    ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    name = to.replace("@", "_at_").replace(".", "_") if to else "user"
    path = OUTBOX / f"{ts}_{name}.json"

    payload = {
        "to": to,
        "subject": subject,
        "body_html": body_html,
        "sent_at": datetime.utcnow().isoformat(),
        "method": "mock",
        "note": "Email not actually sent (SendGrid not configured or error occurred)"
    }

    if error:
        payload["error"] = error

    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    logger.info(f"Mock email written to: {path}")

    return {
        "ok": True,
        "method": "mock",
        "path": str(path),
        "to": to,
        "subject": subject,
        "note": "Email saved to disk (not actually sent)"
    }


def send_phishing_email(
    to: str,
    subject: str,
    body_html: str,
    email_id: str
) -> Dict[str, Any]:
    """
    Send phishing simulation email with tracking

    Args:
        to: Recipient email
        subject: Email subject
        body_html: HTML body (should include tracking links/pixel)
        email_id: Unique email ID for tracking

    Returns:
        Send result dict
    """
    logger.info(f"Sending phishing email {email_id} to {to}")

    result = send_email(to, subject, body_html)
    result["email_id"] = email_id

    return result
