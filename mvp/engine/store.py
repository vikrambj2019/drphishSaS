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

