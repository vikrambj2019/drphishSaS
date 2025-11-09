"""Generate point-of-click educational feedback for users who clicked phishing emails."""

from typing import Dict, Any
from .template_loader import load_catalog_templates
from .store import find_user
from ..ai.openai_client import chat
from ..ai.prompts import educational_feedback_prompt


def generate_educational_feedback(
    user_id: str,
    template_id: str,
    subject: str,
    body: str
) -> Dict[str, Any]:
    """Generate specific educational feedback about why an email was phishing.

    Args:
        user_id: ID of user who clicked
        template_id: Template ID of the phishing email
        subject: The actual subject line sent
        body: The actual email body sent (with placeholders filled)

    Returns:
        Dict with 'feedback_email' containing the educational message
    """
    # Get user info
    user = find_user(user_id)
    user_name = user.get("name", "Employee") if user else "Employee"
    first_name = user_name.split()[0] if user_name else "there"

    # Get template metadata for context
    templates = load_catalog_templates()
    template = templates.get(template_id, {})
    template_meta = template.get("meta", {})

    # Generate the prompt
    prompt = educational_feedback_prompt(
        user_name=first_name,
        subject=subject,
        body=body,
        template_meta=template_meta
    )

    # Call LLM
    system_message = "You are an expert cybersecurity trainer specializing in phishing awareness education."
    messages = [
        {
            "role": "system",
            "content": system_message
        },
        {
            "role": "user",
            "content": prompt
        }
    ]

    response = chat(messages)
    feedback_text = response.get("content", "") if response else ""

    # Fallback if LLM fails
    if not feedback_text:
        feedback_text = _generate_fallback_feedback(first_name, subject, template_meta)

    return {
        "user_id": user_id,
        "template_id": template_id,
        "feedback_email": feedback_text,
        "educational_type": "point_of_click",
        "llm_context": {
            "system_prompt": system_message,
            "user_prompt": prompt,
            "messages": messages
        }
    }


def _generate_fallback_feedback(user_name: str, subject: str, template_meta: Dict[str, Any]) -> str:
    """Generate basic feedback if LLM fails."""
    category = template_meta.get("category", "phishing")

    return f"""Hi {user_name},

You just clicked on a simulated phishing email as part of our security awareness training.

**What happened:**
You received an email with the subject "{subject}" which was designed to test your ability to recognize phishing attempts.

**Common red flags to watch for:**
• Suspicious sender email addresses that don't match the claimed organization
• Urgent language pressuring you to act immediately
• Requests for sensitive information (passwords, financial data, SSN)
• Links to unfamiliar domains (always hover before clicking!)
• Generic greetings instead of your actual name
• Grammar or spelling errors

**What to do next:**
1. Review the email again and try to spot the warning signs
2. When in doubt, verify requests through official channels
3. Report suspicious emails to IT security

This was a learning opportunity - you're now more aware! If you have questions, please reach out to the security team.

Stay vigilant!
Security Awareness Team"""
