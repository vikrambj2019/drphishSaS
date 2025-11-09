from typing import Dict, Any
from pathlib import Path
from .template_loader import load_catalog_templates
from .educational_feedback import generate_educational_feedback
from ..ai.openai_client import chat
from ..ai.prompts import thank_you_prompt
from .store import append_jsonl, events_path, find_user


def _thank_you_note(user: Dict[str, Any], template_meta: Dict[str, Any]) -> str:
    first = (user.get("name") or "").split(" ")[0] if user else ""
    title = template_meta.get("title", template_meta.get("id", "the email"))
    system = {
        "role": "system",
        "content": "You are a security leader (CISO). Be brief, warm, and professional.",
    }
    user_msg = {"role": "user", "content": thank_you_prompt(first, title)}
    resp = chat([system, user_msg])
    return (resp or {}).get("content", "Thank you for reporting this phishing simulation promptly. Your vigilance helps keep everyone safe.")


def decide_action(event: Dict[str, Any]) -> Dict[str, Any]:
    """Map user event to action and persist audit trail.

    - reported → send_thanks
    - clicked → assign_learning + educational_feedback
    - opened/delivered → none
    """
    action = "none"
    message = None
    failure_tags = []
    educational_feedback = None
    llm_context = None

    if event["event"] == "reported":
        action = "send_thanks"
        # Personalize with LLM
        user = find_user(event.get("user_id"))
        templates = load_catalog_templates()
        tmeta = templates.get(event.get("template_id"), {}).get("meta", {})
        message = _thank_you_note(user or {}, tmeta)

    elif event["event"] == "clicked":
        action = "assign_learning"
        # crude mapping; refined by Learning Agent later
        failure_tags = ["link", "urgency"]

        # Generate point-of-click educational feedback
        metadata = event.get("metadata", {})
        subject = metadata.get("subject", "")
        body = metadata.get("body", "")

        if subject and body:
            feedback_result = generate_educational_feedback(
                user_id=event.get("user_id"),
                template_id=event.get("template_id"),
                subject=subject,
                body=body
            )
            educational_feedback = feedback_result.get("feedback_email")
            message = educational_feedback  # Also set as primary message
            llm_context = feedback_result.get("llm_context")

    record = {"event": event, "action": action}
    append_jsonl(events_path(), record)

    return {
        "action": action,
        "message": message,
        "failure_tags": failure_tags,
        "educational_feedback": educational_feedback,
        "llm_context": llm_context
    }
