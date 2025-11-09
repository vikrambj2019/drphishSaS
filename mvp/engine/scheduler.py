from datetime import datetime, timedelta
from pathlib import Path
import os
import json
from typing import List, Dict, Any

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def _load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def select_daily_candidates() -> List[Dict[str, Any]]:
    users = _load_json(DATA_DIR / "users.json", default=[])
    telemetry = _load_json(DATA_DIR / "telemetry.json", default={})
    cooldown_days = int(os.getenv("SEND_COOLDOWN_DAYS", 7))
    daily_limit = int(os.getenv("DAILY_SEND_LIMIT", 50))

    now = datetime.utcnow()
    eligible = []
    for u in users:
        last = u.get("last_sent_at")
        if last:
            try:
                last_dt = datetime.fromisoformat(last)
            except Exception:
                last_dt = now - timedelta(days=cooldown_days + 1)
        else:
            last_dt = now - timedelta(days=365)

        if now - last_dt >= timedelta(days=cooldown_days):
            eligible.append(u)

    # naive prioritization: more clicks first
    eligible.sort(
        key=lambda x: (telemetry.get(x["id"], {}).get("previous_clicks", 0)),
        reverse=True,
    )

    return eligible[:daily_limit]

