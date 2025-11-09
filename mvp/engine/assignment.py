"""Learning module assignment engine - NOW POWERED BY LANGGRAPH!

This module coordinates the intelligent assignment of learning modules
using the LangGraph Module Selector Agent.
"""

from typing import List, Dict, Any
from pathlib import Path
import json
import logging

logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def _load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _save_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def assign_learning(
    user_id: str,
    failure_tags: List[str] = None,
    template_id: str = None
) -> Dict[str, Any]:
    """Assign learning modules using LangGraph Module Selector Agent.

    Args:
        user_id: User who clicked the phishing email
        failure_tags: Legacy tags (kept for backward compatibility)
        template_id: Template ID that was clicked

    Returns:
        Dict with assignments, gap_analysis, and learning_path
    """
    logger.info(f"Assigning learning for user {user_id}, template {template_id}")

    try:
        # Try to use LangGraph agent
        from mvp.langgraph_agents.module_selector.graph import invoke_module_selector
        from mvp.langgraph_agents.module_selector.tools import (
            load_all_modules,
            load_template_details,
            load_user,
            load_telemetry,
            load_assignments,
            build_user_history
        )

        # Load user data
        user = load_user(user_id)
        if not user:
            logger.warning(f"User {user_id} not found, using defaults")
            user = {
                "id": user_id,
                "name": "Unknown User",
                "job_title": "Employee",
                "department": "General"
            }

        # Load clicked template details
        clicked_email = load_template_details(template_id) if template_id else {}
        if not clicked_email:
            logger.warning(f"Template {template_id} not found, using defaults")
            clicked_email = {
                "template_id": template_id or "unknown",
                "category": "Unknown",
                "complexity": "Medium",
                "subject": "Unknown"
            }

        # Build user history
        telemetry = load_telemetry()
        assignments = load_assignments()
        user_history = build_user_history(user_id, telemetry, assignments)

        # Load available modules
        available_modules = load_all_modules()

        # Invoke LangGraph agent
        result = invoke_module_selector(
            user_id=user_id,
            user_profile=user,
            clicked_email=clicked_email,
            user_history=user_history,
            available_modules=available_modules
        )

        # Persist assignments
        if result.get('assignments'):
            assignments_path = DATA_DIR / "assignments.json"
            all_assignments = _load_json(assignments_path, default=[])
            all_assignments.extend(result['assignments'])
            _save_json(assignments_path, all_assignments)
            logger.info(f"Saved {len(result['assignments'])} assignments for user {user_id}")

        return result

    except ImportError as e:
        logger.warning(f"LangGraph not available: {e}. Falling back to simple assignment.")
        return _fallback_assignment(user_id, failure_tags)

    except Exception as e:
        logger.error(f"Error in LangGraph assignment: {e}", exc_info=True)
        return _fallback_assignment(user_id, failure_tags)


def _fallback_assignment(user_id: str, failure_tags: List[str] = None) -> Dict[str, Any]:
    """Simple fallback assignment logic (original implementation).

    Used when LangGraph is not available or fails.
    """
    logger.info("Using fallback assignment logic")

    failure_tags = failure_tags or []

    # simple rules (original logic)
    if "link" in failure_tags:
        module_id = "url-inspection"
        sections = ["spotting-domains", "hovering-links"]
    else:
        module_id = "email-auth-basics"
        sections = ["spf-dkim-dmarc"]

    assignment = {
        "user_id": user_id,
        "module_id": module_id,
        "sections": sections,
        "priority": "medium",
        "reason": "Fallback assignment (LangGraph unavailable)",
        "status": "pending"
    }

    # Persist
    assignments_path = DATA_DIR / "assignments.json"
    assignments = _load_json(assignments_path, default=[])
    assignments.append(assignment)
    _save_json(assignments_path, assignments)

    return {
        "assignments": [assignment],
        "gap_analysis": {
            "primary_weakness": "General phishing awareness",
            "risk_level": "medium",
            "recommendation": "Complete assigned module",
            "reasoning": "Fallback assignment used"
        },
        "learning_path": {
            "current_stage": "beginner",
            "next_milestone": "Complete first module",
            "total_modules_needed": 1,
            "progress_percentage": 0
        },
        "agent_version": "fallback",
        "error": "LangGraph unavailable - using simple assignment"
    }
