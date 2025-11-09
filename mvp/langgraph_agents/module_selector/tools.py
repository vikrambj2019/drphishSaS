"""Helper tools for Module Selector Agent.

Functions to load data, build context, and prepare inputs for the agent.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import json
from datetime import datetime, timedelta


# Paths
ROOT = Path(__file__).resolve().parents[2]  # Points to mvp/
MODULES_DIR = ROOT / "modules"
DATA_DIR = ROOT / "data"
TEMPLATES_DIR = ROOT / "templates"


def load_all_modules() -> List[Dict[str, Any]]:
    """Load metadata for all available learning modules.

    Returns:
        List of module metadata dictionaries
    """
    modules = []

    for module_file in sorted(MODULES_DIR.glob("*.md")):
        try:
            content = module_file.read_text(encoding="utf-8")

            # Parse YAML frontmatter
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    frontmatter = parts[1]
                    metadata = _parse_yaml_frontmatter(frontmatter)
                    metadata['file'] = module_file.name
                    modules.append(metadata)
        except Exception as e:
            print(f"Warning: Could not load module {module_file.name}: {e}")

    return modules


def _parse_yaml_frontmatter(yaml_str: str) -> Dict[str, Any]:
    """Parse YAML frontmatter into dict.

    This is a simple parser - for production, use PyYAML.
    """
    metadata = {}
    current_key = None
    current_list = []
    in_list_section = False

    for line in yaml_str.split('\n'):
        line = line.strip()
        if not line or line.startswith('#'):
            continue

        if ': ' in line and not line.startswith('-'):
            # Key-value pair
            if current_key and current_list:
                metadata[current_key] = current_list
                current_list = []
                in_list_section = False

            key, value = line.split(': ', 1)
            current_key = key.strip()
            value = value.strip()

            # Handle different value types
            if value.startswith('[') and value.endswith(']'):
                # Inline list - parse manually to avoid JSON issues
                try:
                    # Try JSON parsing first
                    metadata[current_key] = json.loads(value)
                except:
                    # Fallback: parse manually
                    items = value[1:-1].split(',')
                    metadata[current_key] = [item.strip().strip('"').strip("'") for item in items if item.strip()]
                current_key = None
            elif not value:
                # Empty value, likely a list follows
                in_list_section = True
            elif value.lower() in ('true', 'false'):
                metadata[current_key] = value.lower() == 'true'
                current_key = None
            elif value.isdigit():
                metadata[current_key] = int(value)
                current_key = None
            else:
                metadata[current_key] = value
                current_key = None

        elif line.startswith('- ') and current_key:
            # List item under a key
            item = line[2:].strip()

            # Check if this is a nested structure (sections, prerequisites, etc)
            if 'id:' in item or 'title:' in item or 'duration_minutes:' in item:
                # This is a nested object in sections/learning_outcomes - skip detailed parsing
                continue
            else:
                current_list.append(item)

    # Add final list if any
    if current_key and current_list:
        metadata[current_key] = current_list

    return metadata


def build_user_history(
    user_id: str,
    telemetry: Dict[str, Any],
    assignments: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """Build comprehensive user history for the agent.

    Args:
        user_id: User ID
        telemetry: Telemetry data for this user
        assignments: All assignments for this user

    Returns:
        Structured history dict
    """
    user_telemetry = telemetry.get(user_id, {})

    # Calculate totals
    total_clicks = user_telemetry.get('previous_clicks', 0)
    total_reports = user_telemetry.get('previous_reports', 0)
    total_successes = user_telemetry.get('previous_successes', 0)
    total_sent = user_telemetry.get('total_sent', 0)

    # Build previous clicks list (if available in telemetry)
    previous_clicks = user_telemetry.get('click_history', [])

    # Build module history
    modules_assigned = [a for a in assignments if a.get('user_id') == user_id]
    modules_completed = [a.get('module_id') for a in modules_assigned if a.get('status') == 'completed']

    # Assess trend
    trend = "stable"
    if total_sent >= 3:
        recent_clicks = user_telemetry.get('recent_clicks', 0)  # Last 3 emails
        if recent_clicks == 0:
            trend = "improving"
        elif recent_clicks >= 2:
            trend = "declining"

    return {
        "total_sent": total_sent,
        "total_clicks": total_clicks,
        "total_reports": total_reports,
        "total_successes": total_successes,
        "previous_clicks": previous_clicks,
        "modules_assigned": modules_assigned,
        "modules_completed": modules_completed,
        "trend": trend,
        "improvement_rate": _calculate_improvement_rate(user_telemetry)
    }


def _calculate_improvement_rate(telemetry: Dict[str, Any]) -> float:
    """Calculate user's improvement rate (-1.0 to 1.0).

    Positive = improving, Negative = declining, 0 = stable
    """
    total_sent = telemetry.get('total_sent', 0)
    if total_sent < 3:
        return 0.0  # Not enough data

    total_clicks = telemetry.get('previous_clicks', 0)
    total_reports = telemetry.get('previous_reports', 0)

    click_rate = total_clicks / total_sent if total_sent > 0 else 0
    report_rate = total_reports / total_sent if total_sent > 0 else 0

    # Simple improvement metric: more reports = good, fewer clicks = good
    # Scale from -1 (all clicks, no reports) to +1 (all reports, no clicks)
    improvement = (report_rate - click_rate)

    return max(-1.0, min(1.0, improvement))


def load_template_details(template_id: str) -> Optional[Dict[str, Any]]:
    """Load full details for a specific email template.

    Args:
        template_id: Template ID to load

    Returns:
        Template metadata dict or None if not found
    """
    from mvp.engine.template_loader import load_catalog_templates

    templates = load_catalog_templates()
    template = templates.get(template_id)

    if not template:
        return None

    meta = template.get('meta', {})
    return {
        "template_id": template_id,
        "title": meta.get('title', ''),
        "category": meta.get('category', ''),
        "complexity": meta.get('complexity', meta.get('difficulty', 'Medium')),
        "target_roles": meta.get('target_roles', ''),
        "subject": template.get('subject', ''),
        "body_preview": template.get('body', '')[:200] + "..." if template.get('body') else ""
    }


def calculate_due_date(priority: str) -> str:
    """Calculate due date based on priority.

    Args:
        priority: critical, high, medium, or low

    Returns:
        ISO format date string (YYYY-MM-DD)
    """
    days_map = {
        "critical": 7,
        "high": 14,
        "medium": 21,
        "low": 30
    }

    days = days_map.get(priority.lower(), 14)
    due_date = datetime.utcnow() + timedelta(days=days)
    return due_date.date().isoformat()


def load_user(user_id: str) -> Optional[Dict[str, Any]]:
    """Load user profile from data store.

    Args:
        user_id: User ID

    Returns:
        User dict or None
    """
    from mvp.engine.store import find_user
    return find_user(user_id)


def load_telemetry() -> Dict[str, Any]:
    """Load all telemetry data.

    Returns:
        Telemetry dict
    """
    from mvp.engine.store import load_telemetry
    return load_telemetry()


def load_assignments() -> List[Dict[str, Any]]:
    """Load all assignment records.

    Returns:
        List of assignments
    """
    assignments_path = DATA_DIR / "assignments.json"

    if not assignments_path.exists():
        return []

    try:
        return json.loads(assignments_path.read_text(encoding="utf-8"))
    except Exception:
        return []
