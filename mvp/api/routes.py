from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional, Literal

from mvp.engine.selector import select_email
from mvp.engine.response import decide_action
from mvp.engine.assignment import assign_learning
from mvp.engine.scheduler import select_daily_candidates
from mvp.engine.store import load_telemetry, save_telemetry
from mvp.engine.chatbot import answer as chat_answer
from mvp.engine.educational_feedback import generate_educational_feedback


router = APIRouter()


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
