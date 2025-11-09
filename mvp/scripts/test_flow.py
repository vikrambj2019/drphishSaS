"""End-to-end test runner for MVP APIs.

Usage examples:
  python -m mvp.scripts.test_flow \
    --user '{"id":"u_001","name":"Alex Chen","job_title":"Finance Manager"}'

  # Or let it load the first user from mvp/data/users.json
  python -m mvp.scripts.test_flow

Prompts you to simulate user action: clicked (y) or reported (n/report).
If clicked → assigns a learning module and prints the assignment.
If reported → prints a short CISO thank-you note.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def _post_json(url: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    req = Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(req) as resp:
        body = resp.read().decode("utf-8")
        return json.loads(body)


def _load_default_user() -> Dict[str, Any] | None:
    path = DATA / "users.json"
    if not path.exists():
        return None
    try:
        users = json.loads(path.read_text(encoding="utf-8"))
        return users[0] if users else None
    except Exception:
        return None


def _load_telemetry_for(user_id: str) -> Dict[str, Any]:
    tpath = DATA / "telemetry.json"
    if not tpath.exists():
        return {"previous_clicks": 0, "avg_read_seconds": 0.0, "last_template_ids": []}
    try:
        t = json.loads(tpath.read_text(encoding="utf-8"))
        return t.get(user_id, {"previous_clicks": 0, "avg_read_seconds": 0.0, "last_template_ids": []})
    except Exception:
        return {"previous_clicks": 0, "avg_read_seconds": 0.0, "last_template_ids": []}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Test MVP API flow")
    p.add_argument("--base-url", default="http://localhost:8080", help="API base URL")
    p.add_argument("--user", help="User JSON string with id,name,job_title")
    args = p.parse_args(argv)

    # Resolve user
    if args.user:
        user = json.loads(args.user)
    else:
        user = _load_default_user()
        if not user:
            print("No user provided and no users.json found.")
            return 2

    telemetry = _load_telemetry_for(user.get("id"))

    # 1) Select email
    payload = {"user": user, "telemetry": telemetry}
    sel = _post_json(f"{args.base_url}/api/select-email", payload)
    print("\n--- Selected Email ---")
    print(f"Template: {sel.get('template_id')}")
    print(f"Subject : {sel.get('subject')}")
    print(f"Rationale: {sel.get('rationale')}")
    print("Body:\n" + (sel.get("body_md") or ""))

    # 2) Simulate user action
    choice = input("\nDid the user click the link? [y/N or 'report']: ").strip().lower()
    if choice in ("y", "yes", "clicked"):
        evt = {
            "user_id": user["id"],
            "template_id": sel["template_id"],
            "event": "clicked",
            "metadata": {
                "subject": sel.get("subject"),
                "body": sel.get("body_md"),
            },
        }
        action = _post_json(f"{args.base_url}/api/event", evt)
        print("\nEvent processed:")
        print(json.dumps(action, indent=2))

        # Display LLM context (prompt + messages)
        if action.get("llm_context"):
            print("\n" + "="*80)
            print("LLM CONTEXT (How the feedback was generated)")
            print("="*80)
            llm_ctx = action.get("llm_context")
            print("\n[SYSTEM PROMPT]")
            print(llm_ctx.get("system_prompt", ""))
            print("\n[USER PROMPT]")
            print(llm_ctx.get("user_prompt", ""))
            print("="*80)

        # Display educational feedback if available
        if action.get("educational_feedback"):
            print("\n" + "="*80)
            print("EDUCATIONAL FEEDBACK (Generated Response)")
            print("="*80)
            print(action.get("educational_feedback"))
            print("="*80)

        if action.get("action") == "assign_learning":
            al = _post_json(
                f"{args.base_url}/api/assign-learning",
                {
                    "user_id": user["id"],
                    "failure_tags": action.get("failure_tags", []),
                    "template_id": sel["template_id"]  # NEW: Pass template for LangGraph
                },
            )
            print("\nAssigned Training:")
            print(json.dumps(al, indent=2))

            # Display LangGraph reasoning if available
            if al.get("gap_analysis"):
                print("\n" + "="*80)
                print("GAP ANALYSIS (LangGraph Agent Reasoning)")
                print("="*80)
                gap = al.get("gap_analysis")
                print(f"Primary Weakness: {gap.get('primary_weakness')}")
                print(f"Risk Level: {gap.get('risk_level')}")
                print(f"Trend: {gap.get('trend')}")
                print(f"Recommendation: {gap.get('recommendation')}")
                print(f"\nReasoning: {gap.get('reasoning')}")
                print("="*80)

            if al.get("learning_path"):
                print("\n" + "="*80)
                print("LEARNING PATH")
                print("="*80)
                lp = al.get("learning_path")
                print(f"Current Stage: {lp.get('current_stage')}")
                print(f"Next Milestone: {lp.get('next_milestone')}")
                print(f"Progress: {lp.get('progress_percentage')}%")
                print("="*80)
        else:
            print("No training assigned.")
    else:
        # Treat as reported → thank-you
        evt = {
            "user_id": user["id"],
            "template_id": sel["template_id"],
            "event": "reported",
            "metadata": {},
        }
        action = _post_json(f"{args.base_url}/api/event", evt)
        print("\nThank-you message to user:")
        print(action.get("message") or "(no message)")

    print("\nDone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

