"""Email outbox mock for the MVP.

Writes outgoing messages to mvp/data/outbox/<timestamp>_<user>.json for review.
"""
from pathlib import Path
from datetime import datetime
import json

OUTBOX = Path(__file__).resolve().parents[1] / "data" / "outbox"


def send_email(to: str, subject: str, body_md: str):
    OUTBOX.mkdir(parents=True, exist_ok=True)
    ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    name = to.replace(" ", "_") if to else "user"
    path = OUTBOX / f"{ts}_{name}.json"
    payload = {"to": to, "subject": subject, "body_md": body_md}
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return {"ok": True, "path": str(path)}

