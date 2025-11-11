"""
Tracking infrastructure for email opens and clicks

Generates tracking URLs and handles pixel generation.
"""

import os
import uuid
import base64
from typing import Dict, Any


# 1x1 transparent GIF pixel (base64 encoded)
TRACKING_PIXEL = base64.b64decode(
    'R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'
)


def generate_email_id() -> str:
    """Generate unique email ID for tracking"""
    return str(uuid.uuid4())


def generate_tracking_url(email_id: str, action: str = "click") -> str:
    """
    Generate tracking URL for email

    Args:
        email_id: Unique email identifier
        action: Type of action ("click" or "open")

    Returns:
        Full tracking URL
    """
    base_url = os.getenv("BASE_URL", "http://localhost:8080")
    return f"{base_url}/track/{email_id}/{action}"


def get_tracking_pixel_url(email_id: str) -> str:
    """
    Get tracking pixel URL for email opens

    Args:
        email_id: Unique email identifier

    Returns:
        Tracking pixel URL
    """
    return generate_tracking_url(email_id, "open")


def get_click_tracking_url(email_id: str) -> str:
    """
    Get click tracking URL

    Args:
        email_id: Unique email identifier

    Returns:
        Click tracking URL
    """
    return generate_tracking_url(email_id, "click")


def inject_tracking_into_body(body: str, email_id: str) -> str:
    """
    Inject tracking links and pixel into email body

    Args:
        body: Original email HTML body
        email_id: Unique email identifier

    Returns:
        Email body with tracking injected
    """
    click_url = get_click_tracking_url(email_id)
    pixel_url = get_tracking_pixel_url(email_id)

    # Replace placeholder with tracking link
    if "{{tracking_link}}" in body:
        body = body.replace("{{tracking_link}}", click_url)
    elif "{{TRACKING_LINK}}" in body:
        body = body.replace("{{TRACKING_LINK}}", click_url)
    else:
        # If no placeholder, add tracking link at end
        body += f'\n<p><a href="{click_url}">Click here to verify</a></p>'

    # Add tracking pixel at the end
    body += f'\n<img src="{pixel_url}" width="1" height="1" alt="" />'

    return body


def build_email_metadata(
    email_id: str,
    user_id: str,
    template_id: str,
    recipient_email: str,
    subject: str
) -> Dict[str, Any]:
    """
    Build email metadata for storage

    Args:
        email_id: Unique email identifier
        user_id: User who received the email
        template_id: Template used
        recipient_email: Recipient email address
        subject: Email subject

    Returns:
        Email metadata dict
    """
    from datetime import datetime

    return {
        "email_id": email_id,
        "user_id": user_id,
        "template_id": template_id,
        "recipient_email": recipient_email,
        "subject": subject,
        "sent_at": datetime.utcnow().isoformat(),
        "opened_at": None,
        "clicked_at": None,
        "reported_at": None,
        "status": "sent",
        "tracking_urls": {
            "click": get_click_tracking_url(email_id),
            "open": get_tracking_pixel_url(email_id)
        }
    }


def get_tracking_pixel_bytes() -> bytes:
    """
    Get 1x1 transparent GIF pixel as bytes

    Returns:
        GIF image bytes
    """
    return TRACKING_PIXEL
