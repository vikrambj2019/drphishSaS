"""Utility to (re)seed MVP data.

This script is a placeholder; it ensures data files exist with minimal content.
"""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def ensure(path: Path, default):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(json.dumps(default, indent=2), encoding="utf-8")


def main():
    ensure(DATA / "users.json", [])
    ensure(DATA / "telemetry.json", {})
    ensure(DATA / "assignments.json", [])
    print("Seed ensured.")


if __name__ == "__main__":
    main()

