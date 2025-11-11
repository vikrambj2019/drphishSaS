import os
from fastapi import APIRouter
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional, Literal

from mvp.engine.selector import select_email
from mvp.engine.response import decide_action
from mvp.engine.assignment import assign_learning
from mvp.engine.scheduler import select_daily_candidates
from mvp.engine.store import (
    load_telemetry, save_telemetry,
    save_sent_email, get_sent_email, update_email_event, get_user_emails,
    load_sent_emails, load_users
)
from mvp.engine.chatbot import answer as chat_answer
from mvp.engine.educational_feedback import generate_educational_feedback
from mvp.engine.tracking import (
    generate_email_id, inject_tracking_into_body,
    build_email_metadata, get_tracking_pixel_bytes
)
from mvp.engine.mailer import send_phishing_email


router = APIRouter()
tracking_router = APIRouter()  # Separate router for external tracking URLs (no /api prefix)


class User(BaseModel):
    id: str
    name: str
    job_title: str


class Telemetry(BaseModel):
    previous_clicks: int = 0
    avg_read_seconds: float = 0.0
    last_template_ids: List[str] = Field(default_factory=list)


class SelectEmailRequest(BaseModel):
    user: User
    telemetry: Telemetry


class SelectedEmail(BaseModel):
    template_id: str
    subject: str
    body_md: str
    substitutions: Dict[str, Any] = Field(default_factory=dict)
    rationale: Optional[str] = None


@router.post("/select-email", response_model=SelectedEmail)
def api_select_email(req: SelectEmailRequest):
    result = select_email(req.user.dict(), req.telemetry.dict())
    # persist last_template_ids update
    telemetry = load_telemetry()
    u_id = req.user.id
    user_t = telemetry.get(u_id, {})
    last = user_t.get("last_template_ids", []) or []
    last = [x for x in last if x != result["template_id"]]
    last.insert(0, result["template_id"])
    user_t.update({
        "previous_clicks": user_t.get("previous_clicks", req.telemetry.previous_clicks),
        "avg_read_seconds": user_t.get("avg_read_seconds", req.telemetry.avg_read_seconds),
        "last_template_ids": last[:5],
    })
    telemetry[u_id] = user_t
    save_telemetry(telemetry)
    return result


class Event(BaseModel):
    user_id: str
    template_id: str
    event: Literal["delivered", "opened", "clicked", "reported"]
    metadata: Dict[str, Any] = Field(default_factory=dict)


@router.post("/event")
def api_event(evt: Event):
    return decide_action(evt.dict())


class AssignLearningRequest(BaseModel):
    user_id: str
    failure_tags: List[str] = []
    template_id: Optional[str] = None  # NEW: For LangGraph agent


@router.post("/assign-learning")
def api_assign_learning(req: AssignLearningRequest):
    """Assign learning modules (now powered by LangGraph!).

    Returns enhanced response with:
    - assignments: List of assigned modules with priority, sections, reasons
    - gap_analysis: LLM analysis of user's knowledge gaps
    - learning_path: User's learning journey and progress
    """
    return assign_learning(req.user_id, req.failure_tags, req.template_id)


@router.get("/schedule/daily")
def api_schedule_daily():
    return {"candidates": select_daily_candidates()}


class ChatRequest(BaseModel):
    question: str


@router.post("/chat")
def api_chat(req: ChatRequest):
    return {"answer": chat_answer(req.question)}


class EducationalFeedbackRequest(BaseModel):
    user_id: str
    template_id: str
    subject: str
    body: str


@router.post("/educational-feedback")
def api_educational_feedback(req: EducationalFeedbackRequest):
    """Generate point-of-click educational feedback for a clicked phishing email.

    This analyzes the specific email that was sent and generates targeted
    training content explaining what red flags the user missed.
    """
    return generate_educational_feedback(
        user_id=req.user_id,
        template_id=req.template_id,
        subject=req.subject,
        body=req.body
    )


# ============================================================================
# Phase 2: Email Sending & Tracking Endpoints
# ============================================================================

class SendEmailRequest(BaseModel):
    user_id: str
    recipient_email: str
    template_id: str
    subject: str
    body_html: str


@router.post("/send-email")
def api_send_email(req: SendEmailRequest):
    """Send a phishing simulation email with tracking.

    This endpoint:
    1. Generates a unique email ID for tracking
    2. Injects tracking links and pixel into email body
    3. Sends email via SendGrid (or mock mode)
    4. Stores email metadata for future tracking

    Returns:
        Dict with send status, email_id, and tracking URLs
    """
    from datetime import datetime

    # Generate unique tracking ID
    email_id = generate_email_id()

    # Inject tracking into body
    body_with_tracking = inject_tracking_into_body(req.body_html, email_id)

    # Send email
    send_result = send_phishing_email(
        to=req.recipient_email,
        subject=req.subject,
        body_html=body_with_tracking,
        email_id=email_id
    )

    # Build and save email metadata
    metadata = build_email_metadata(
        email_id=email_id,
        user_id=req.user_id,
        template_id=req.template_id,
        recipient_email=req.recipient_email,
        subject=req.subject
    )

    save_sent_email(email_id, metadata)

    return {
        "ok": True,
        "email_id": email_id,
        "send_result": send_result,
        "tracking_urls": metadata["tracking_urls"]
    }


@tracking_router.get("/track/{email_id}/open")
def api_track_open(email_id: str):
    """Handle email open tracking via 1x1 transparent pixel.

    Returns a GIF image while recording the open event.
    """
    from datetime import datetime
    from fastapi.responses import Response

    # Update email record
    timestamp = datetime.utcnow().isoformat()
    update_email_event(email_id, "opened", timestamp)

    # Return tracking pixel
    return Response(
        content=get_tracking_pixel_bytes(),
        media_type="image/gif",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0"
        }
    )


@tracking_router.get("/track/{email_id}/click")
def api_track_click(email_id: str):
    """Handle click tracking and redirect to educational landing page.

    This endpoint:
    1. Records the click event with timestamp
    2. Triggers LangGraph learning assignment
    3. Redirects to educational feedback page
    """
    from datetime import datetime
    from fastapi.responses import RedirectResponse

    # Get email metadata
    email = get_sent_email(email_id)
    if not email:
        return {"ok": False, "error": "Email not found"}

    # Update email record
    timestamp = datetime.utcnow().isoformat()
    update_email_event(email_id, "clicked", timestamp)

    # Trigger learning assignment based on template
    template_id = email.get("template_id")
    user_id = email.get("user_id")

    if template_id and user_id:
        # Use the template's tags to assign learning modules
        # This will trigger the LangGraph agent
        assign_learning(user_id, [], template_id)

    # Redirect to educational landing page
    landing_url = f"/landing?email_id={email_id}"
    return RedirectResponse(url=landing_url, status_code=302)


@tracking_router.get("/landing", response_class=HTMLResponse)
def api_landing_page(email_id: str):
    """Serve educational landing page after user clicks phishing link.

    This page:
    - Shows "You clicked a phishing link!" message
    - Displays red flags the user missed
    - Shows assigned training modules from LangGraph
    - Links to start training

    Args:
        email_id: Query parameter with the email ID
    """
    from pathlib import Path
    from mvp.engine.store import find_user, load_json, assignments_path

    # Get email metadata
    email = get_sent_email(email_id)
    if not email:
        return HTMLResponse(
            content="<h1>Email not found</h1><p>This tracking link is invalid or expired.</p>",
            status_code=404
        )

    user_id = email.get("user_id")
    template_id = email.get("template_id")

    # Get user info
    user = find_user(user_id) or {"id": user_id, "name": "User", "job_title": "Employee"}

    # Get user's assigned modules
    assignments = load_json(assignments_path(), default=[])
    user_assignments = [a for a in assignments if a.get("user_id") == user_id] if isinstance(assignments, list) else assignments.get(user_id, [])

    # Get user stats
    user_emails = get_user_emails(user_id)
    total_sent = len(user_emails)
    clicked = sum(1 for e in user_emails if e.get("clicked_at"))
    click_rate = f"{(clicked / total_sent * 100):.0f}%" if total_sent > 0 else "0%"

    # Determine risk score
    if total_sent == 0:
        risk_score = "NEW"
    elif clicked / total_sent > 0.5:
        risk_score = "HIGH"
    elif clicked / total_sent > 0.2:
        risk_score = "MEDIUM"
    else:
        risk_score = "LOW"

    # Calculate training progress
    completed_modules = sum(1 for assignment in user_assignments if assignment.get("status") == "completed")
    total_modules = len(user_assignments)
    training_progress = f"{completed_modules}/{total_modules}" if total_modules > 0 else "0/0"

    # Generic red flags (would be customized based on template analysis)
    red_flags = [
        "The sender's email address didn't match the claimed organization",
        "The message created artificial urgency to bypass your judgment",
        "The link destination didn't match the legitimate domain",
        "The request was unusual or out-of-process for your role",
        "The email contained subtle spelling or grammar mistakes"
    ]

    # Build modules HTML
    modules_html = ""
    priority_classes = {
        "critical": "priority-critical",
        "high": "priority-high",
        "medium": "priority-medium"
    }

    for assignment in user_assignments[:3]:  # Show top 3
        module_id = assignment.get("module_id", "")
        priority = assignment.get("priority", "medium")
        sections = assignment.get("sections_assigned", [])

        # Module metadata (simplified)
        module_titles = {
            "url-inspection": ("URL Inspection & Link Safety", "15 min • Foundational"),
            "email-auth-basics": ("Email Authentication Basics", "20 min • Intermediate"),
            "credential-protection": ("Credential Protection", "18 min • Intermediate"),
            "pressure-tactics": ("Recognizing Pressure Tactics", "12 min • Foundational"),
            "bec-awareness": ("BEC & CEO Fraud Awareness", "22 min • Advanced"),
            "social-engineering": ("Social Engineering Defense", "25 min • Advanced"),
            "email-analysis": ("Advanced Email Analysis", "20 min • Advanced"),
            "domain-spoofing": ("Domain Spoofing Detection", "15 min • Intermediate"),
            "safe-attachments": ("Safe Attachment Handling", "12 min • Foundational"),
            "reporting-procedures": ("Security Incident Reporting", "10 min • Foundational")
        }

        title, meta = module_titles.get(module_id, (module_id.replace("-", " ").title(), "15 min"))

        modules_html += f'''
            <li class="module-item">
                <div class="module-info">
                    <div class="module-title">{title}</div>
                    <div class="module-meta">{meta}</div>
                </div>
                <span class="priority-badge {priority_classes.get(priority, 'priority-medium')}">{priority.upper()}</span>
            </li>
        '''

    if not modules_html:
        modules_html = '''
            <li class="module-item">
                <div class="module-info">
                    <div class="module-title">URL Inspection & Link Safety</div>
                    <div class="module-meta">15 min • Foundational</div>
                </div>
                <span class="priority-badge priority-critical">CRITICAL</span>
            </li>
        '''

    # Build red flags HTML
    red_flags_html = "\n".join([f'<li>{flag}</li>' for flag in red_flags])

    # Load template
    template_path = Path(__file__).resolve().parents[1] / "templates" / "landing_page.html"
    html_content = template_path.read_text(encoding="utf-8")

    # Replace placeholders
    html_content = html_content.replace('{{email_id}}', email_id)
    html_content = html_content.replace('{{user_id}}', user_id)
    html_content = html_content.replace('{{template_id}}', template_id or 'unknown')
    html_content = html_content.replace('{{click_rate}}', click_rate)
    html_content = html_content.replace('{{risk_score}}', risk_score)
    html_content = html_content.replace('{{training_progress}}', training_progress)

    # Replace red flags list
    html_content = html_content.replace(
        '<ul id="red-flags-list">',
        f'<ul id="red-flags-list">\n{red_flags_html}'
    )

    # Replace modules list
    html_content = html_content.replace(
        '<ul class="module-list" id="modules-list">',
        f'<ul class="module-list" id="modules-list">{modules_html}'
    )

    return HTMLResponse(content=html_content)


@router.get("/user/{user_id}/dashboard")
def api_user_dashboard(user_id: str):
    """Get user's phishing simulation dashboard.

    Returns:
        - sent_emails: List of all emails sent to user
        - stats: Click rate, open rate, report rate
        - risk_score: Current risk assessment
        - assigned_modules: Learning modules assigned
    """
    from mvp.engine.store import find_user

    # Get user emails
    emails = get_user_emails(user_id)

    # Calculate stats
    total = len(emails)
    opened = sum(1 for e in emails if e.get("opened_at"))
    clicked = sum(1 for e in emails if e.get("clicked_at"))
    reported = sum(1 for e in emails if e.get("reported_at"))

    stats = {
        "total_sent": total,
        "opened": opened,
        "clicked": clicked,
        "reported": reported,
        "open_rate": (opened / total * 100) if total > 0 else 0,
        "click_rate": (clicked / total * 100) if total > 0 else 0,
        "report_rate": (reported / total * 100) if total > 0 else 0
    }

    # Calculate risk score (inverse of report rate)
    risk_score = "low"
    if stats["click_rate"] > 50:
        risk_score = "high"
    elif stats["click_rate"] > 20:
        risk_score = "medium"

    # Get user info (may be None if user doesn't exist yet)
    user = find_user(user_id) or {
        "id": user_id,
        "name": "Unknown User",
        "job_title": "N/A"
    }

    return {
        "user": user,
        "emails": emails,
        "stats": stats,
        "risk_score": risk_score
    }


class ModuleCompleteRequest(BaseModel):
    user_id: str
    module_id: str
    section_ids: List[str] = Field(default_factory=list)
    score: Optional[float] = None
    time_spent_seconds: Optional[int] = None


@router.post("/module/{module_id}/complete")
def api_module_complete(module_id: str, req: ModuleCompleteRequest):
    """Record module completion for a user.

    This endpoint tracks:
    - Which modules/sections were completed
    - Quiz scores (if applicable)
    - Time spent on learning

    This data feeds back into the LangGraph agent for adaptive difficulty.
    """
    from datetime import datetime

    completion_record = {
        "user_id": req.user_id,
        "module_id": module_id,
        "section_ids": req.section_ids,
        "score": req.score,
        "time_spent_seconds": req.time_spent_seconds,
        "completed_at": datetime.utcnow().isoformat()
    }

    # Append to events log
    from mvp.engine.store import append_jsonl, events_path
    append_jsonl(events_path(), {
        "type": "module_completed",
        "data": completion_record
    })

    return {
        "ok": True,
        "message": f"Module {module_id} marked complete for user {req.user_id}",
        "completion": completion_record
    }


# ============================================================================
# Phase 7: Admin Dashboard Endpoint
# ============================================================================

@router.get("/admin/stats")
def api_admin_stats():
    """Get comprehensive admin dashboard statistics.

    Returns:
        - Campaign stats: total sent, opened, clicked, reported
        - Recent activity: last 20 email events
        - User progress: top performers and at-risk users
        - System health: storage sizes, API status
    """
    from mvp.engine.store import load_json, assignments_path
    from datetime import datetime, timedelta
    from pathlib import Path

    # Get all sent emails
    all_emails = load_sent_emails()

    # Campaign statistics
    total_sent = len(all_emails)
    total_opened = sum(1 for e in all_emails.values() if e.get("opened_at"))
    total_clicked = sum(1 for e in all_emails.values() if e.get("clicked_at"))
    total_reported = sum(1 for e in all_emails.values() if e.get("reported_at"))

    open_rate = (total_opened / total_sent * 100) if total_sent > 0 else 0
    click_rate = (total_clicked / total_sent * 100) if total_sent > 0 else 0
    report_rate = (total_reported / total_sent * 100) if total_sent > 0 else 0

    campaign_stats = {
        "total_sent": total_sent,
        "total_opened": total_opened,
        "total_clicked": total_clicked,
        "total_reported": total_reported,
        "open_rate": round(open_rate, 1),
        "click_rate": round(click_rate, 1),
        "report_rate": round(report_rate, 1)
    }

    # Recent activity (last 20 emails)
    recent_emails = []
    for email_id, email in sorted(
        all_emails.items(),
        key=lambda x: x[1].get("sent_at", ""),
        reverse=True
    )[:20]:
        recent_emails.append({
            "email_id": email_id,
            "user_id": email.get("user_id"),
            "template_id": email.get("template_id"),
            "recipient_email": email.get("recipient_email"),
            "subject": email.get("subject"),
            "sent_at": email.get("sent_at"),
            "status": email.get("status"),
            "opened_at": email.get("opened_at"),
            "clicked_at": email.get("clicked_at")
        })

    # User statistics
    users = load_users()
    user_stats = []

    for user in users:
        user_id = user.get("id")
        user_emails = get_user_emails(user_id)

        if not user_emails:
            continue

        total = len(user_emails)
        clicked = sum(1 for e in user_emails if e.get("clicked_at"))
        reported = sum(1 for e in user_emails if e.get("reported_at"))

        click_rate_user = (clicked / total * 100) if total > 0 else 0
        report_rate_user = (reported / total * 100) if total > 0 else 0

        # Risk assessment
        if click_rate_user > 50:
            risk = "high"
        elif click_rate_user > 20:
            risk = "medium"
        else:
            risk = "low"

        user_stats.append({
            "user_id": user_id,
            "name": user.get("name", "Unknown"),
            "job_title": user.get("job_title", "N/A"),
            "emails_sent": total,
            "click_rate": round(click_rate_user, 1),
            "report_rate": round(report_rate_user, 1),
            "risk_level": risk
        })

    # Sort by risk level (high first) then by click rate
    risk_order = {"high": 0, "medium": 1, "low": 2}
    user_stats.sort(key=lambda x: (risk_order[x["risk_level"]], -x["click_rate"]))

    # Module assignment statistics
    assignments = load_json(assignments_path(), default=[])
    if isinstance(assignments, list):
        total_assignments = len(assignments)
        completed_assignments = sum(1 for a in assignments if a.get("status") == "completed")
    else:
        # Handle dict format
        total_assignments = sum(len(v) if isinstance(v, list) else 1 for v in assignments.values())
        completed_assignments = 0
        for user_assignments in assignments.values():
            if isinstance(user_assignments, list):
                completed_assignments += sum(1 for a in user_assignments if a.get("status") == "completed")

    completion_rate = (completed_assignments / total_assignments * 100) if total_assignments > 0 else 0

    training_stats = {
        "total_assignments": total_assignments,
        "completed_assignments": completed_assignments,
        "completion_rate": round(completion_rate, 1)
    }

    # System health
    data_dir = Path(__file__).resolve().parents[1] / "data"

    def get_file_size(filename):
        path = data_dir / filename
        return path.stat().st_size if path.exists() else 0

    system_health = {
        "users_file_size": get_file_size("users.json"),
        "telemetry_file_size": get_file_size("telemetry.json"),
        "assignments_file_size": get_file_size("assignments.json"),
        "sent_emails_file_size": get_file_size("sent_emails.json"),
        "events_file_size": get_file_size("events.jsonl"),
        "sendgrid_configured": bool(os.getenv("SENDGRID_API_KEY") and os.getenv("SENDGRID_API_KEY") != "YOUR_SENDGRID_API_KEY_HERE"),
        "sandbox_mode": os.getenv("SENDGRID_SANDBOX_MODE", "false").lower() == "true"
    }

    # Template usage statistics
    template_usage = {}
    for email in all_emails.values():
        template_id = email.get("template_id", "unknown")
        if template_id not in template_usage:
            template_usage[template_id] = {"sent": 0, "clicked": 0, "click_rate": 0}

        template_usage[template_id]["sent"] += 1
        if email.get("clicked_at"):
            template_usage[template_id]["clicked"] += 1

    # Calculate click rates for templates
    for template_id in template_usage:
        sent = template_usage[template_id]["sent"]
        clicked = template_usage[template_id]["clicked"]
        template_usage[template_id]["click_rate"] = round((clicked / sent * 100) if sent > 0 else 0, 1)

    return {
        "campaign_stats": campaign_stats,
        "recent_activity": recent_emails,
        "user_stats": user_stats[:10],  # Top 10 users
        "training_stats": training_stats,
        "template_usage": template_usage,
        "system_health": system_health,
        "generated_at": datetime.utcnow().isoformat()
    }
