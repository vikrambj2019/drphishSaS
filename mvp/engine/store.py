from pathlib import Path
import json
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def _ensure_parent(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)


def load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def save_json(path: Path, data):
    _ensure_parent(path)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def append_jsonl(path: Path, obj: Dict[str, Any]):
    _ensure_parent(path)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(obj) + "\n")


def users_path() -> Path:
    return DATA / "users.json"


def telemetry_path() -> Path:
    return DATA / "telemetry.json"


def assignments_path() -> Path:
    return DATA / "assignments.json"


def events_path() -> Path:
    return DATA / "events.jsonl"


def load_users() -> List[Dict[str, Any]]:
    return load_json(users_path(), default=[])


def find_user(user_id: str) -> Optional[Dict[str, Any]]:
    for u in load_users():
        if u.get("id") == user_id:
            return u
    return None


def load_telemetry() -> Dict[str, Any]:
    return load_json(telemetry_path(), default={})


def save_telemetry(data: Dict[str, Any]):
    save_json(telemetry_path(), data)


def sent_emails_path() -> Path:
    return DATA / "sent_emails.json"


def load_sent_emails() -> Dict[str, Any]:
    """Load all sent emails indexed by email_id"""
    return load_json(sent_emails_path(), default={})


def save_sent_email(email_id: str, metadata: Dict[str, Any]):
    """Save a sent email record"""
    emails = load_sent_emails()
    emails[email_id] = metadata
    save_json(sent_emails_path(), emails)


def get_sent_email(email_id: str) -> Optional[Dict[str, Any]]:
    """Get a specific sent email by ID"""
    emails = load_sent_emails()
    return emails.get(email_id)


def update_email_event(email_id: str, event_type: str, timestamp: str):
    """
    Update email event (opened_at, clicked_at, reported_at)

    Args:
        email_id: Unique email identifier
        event_type: One of 'opened', 'clicked', 'reported'
        timestamp: ISO format timestamp
    """
    emails = load_sent_emails()
    if email_id not in emails:
        return False

    email = emails[email_id]

    # Update the appropriate timestamp
    if event_type == "opened":
        email["opened_at"] = timestamp
        if email["status"] == "sent":
            email["status"] = "opened"
    elif event_type == "clicked":
        email["clicked_at"] = timestamp
        email["status"] = "clicked"
    elif event_type == "reported":
        email["reported_at"] = timestamp
        email["status"] = "reported"

    emails[email_id] = email
    save_json(sent_emails_path(), emails)
    return True


def get_user_emails(user_id: str) -> List[Dict[str, Any]]:
    """Get all emails sent to a specific user"""
    emails = load_sent_emails()
    user_emails = []
    for email_id, email in emails.items():
        if email.get("user_id") == user_id:
            user_emails.append({"email_id": email_id, **email})

    # Sort by sent_at descending
    user_emails.sort(key=lambda x: x.get("sent_at", ""), reverse=True)
    return user_emails

