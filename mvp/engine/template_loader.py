from pathlib import Path
from typing import Dict, Any, Tuple, List
import re


TEMPLATES_DIR = Path(__file__).resolve().parents[1] / "templates"


def _parse_template_file(file_path: Path) -> Dict[str, Dict[str, Any]]:
    """Parse a single template markdown file into structured templates."""
    if not file_path.exists():
        return {}

    text = file_path.read_text(encoding="utf-8")

    # Split into sections starting with ### Template (handles F001, H001, T001, or just 001)
    parts = re.split(r"^###\s+Template\s+[A-Z]?\d+\s*:\s*", text, flags=re.MULTILINE)
    # parts[0] is the preface; ignore
    templates: Dict[str, Dict[str, Any]] = {}

    for part in parts[1:]:
        # Title is up to the first newline
        title_end = part.find("\n")
        title = part[:title_end].strip() if title_end != -1 else part.strip()
        payload = part[title_end + 1 :] if title_end != -1 else ""

        # Extract Metadata block (lines starting with - **Key**: Value)
        meta: Dict[str, Any] = {"title": title}
        meta_matches = re.findall(r"^-\s*\*\*(.+?)\*\*:\s*(.+)$", payload, flags=re.MULTILINE)
        for k, v in meta_matches:
            key = k.strip().lower().replace(" ", "_")
            meta[key] = v.strip()

        # Extract Subject line: **Subject**: <text>
        subj_m = re.search(r"^\*\*Subject\*\*:\s*(.+)$", payload, flags=re.MULTILINE)
        subject = subj_m.group(1).strip() if subj_m else meta.get("title", "")

        # Extract Body code fence content
        body_m = re.search(r"\*\*Body\*\*:\s*```(.*?)```", payload, flags=re.DOTALL)
        body = body_m.group(1).strip() if body_m else ""

        tid = meta.get("id") or meta.get("ID") or title.replace(" ", "_")
        if not tid:
            continue
        templates[str(tid)] = {"meta": meta, "subject": subject, "body": body}

    return templates


def load_catalog_templates() -> Dict[str, Dict[str, Any]]:
    """Load templates from all department-specific template files.

    Loads from:
    - emailtemplate-finance.md
    - emailtemplate-hr.md
    - emailtemplate-technology.md
    - emailtemplate.md (legacy, if exists)

    Returns merged dictionary of all templates.
    """
    all_templates: Dict[str, Dict[str, Any]] = {}

    template_files = [
        "emailtemplate-finance.md",
        "emailtemplate-hr.md",
        "emailtemplate-technology.md",
        "emailtemplate.md",  # legacy support
    ]

    for filename in template_files:
        file_path = TEMPLATES_DIR / filename
        if file_path.exists():
            templates = _parse_template_file(file_path)
            all_templates.update(templates)

    return all_templates

