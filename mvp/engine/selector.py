from typing import Dict, Any, List, Tuple
import os
from .template_loader import load_catalog_templates
from ..ai.openai_client import chat
from ..ai.prompts import selection_prompt


def _get_target_complexity(telemetry: Dict[str, Any]) -> str:
    """Determine target complexity level based on user history.

    Strategy:
    - Start: Medium (level 3)
    - If clicked: decrease to Easy (level 2), then Easy (level 1)
    - If successful (reported/ignored): increase to Hard (level 4), then Very Hard (level 5), then random
    """
    previous_clicks = int(telemetry.get("previous_clicks", 0))
    previous_reports = int(telemetry.get("previous_reports", 0))
    previous_successes = int(telemetry.get("previous_successes", 0))  # reported or ignored
    total_sent = int(telemetry.get("total_sent", 0))

    # First time: start at Medium (level 3)
    if total_sent == 0:
        return "medium"

    # User has been clicking: make it easier
    if previous_clicks > 0:
        if previous_clicks == 1:
            return "medium"  # Give them one more medium chance
        elif previous_clicks == 2:
            return "easy"  # Now make it easier
        else:
            return "easy"  # Keep it easy until they stop clicking

    # User is doing well (reporting or ignoring): increase difficulty
    if previous_successes > 0:
        if previous_successes == 1:
            return "medium"  # Maintain medium
        elif previous_successes == 2:
            return "hard"  # Increase to hard
        elif previous_successes == 3:
            return "hard"  # One more hard
        else:
            # After 4+ successes, randomize between medium, hard, very hard
            import random
            return random.choice(["medium", "hard", "very hard"])  # noqa: S311

    # Default: medium
    return "medium"


def _score_template(meta: Dict[str, Any], user: Dict[str, Any], telemetry: Dict[str, Any]) -> int:
    score = 0
    job = (user.get("job_title") or "").lower()
    dept = (user.get("department") or "").lower()

    # Determine target complexity for this user
    target_complexity = _get_target_complexity(telemetry)

    # Complexity matching: STRONGLY prefer target complexity
    complexity = str(meta.get("complexity", meta.get("difficulty", "Medium"))).lower()
    if complexity == target_complexity:
        score += 10  # Strong preference for target complexity
    elif target_complexity == "medium" and complexity in {"easy", "medium"}:
        score += 5  # Medium can accept easy as fallback
    elif target_complexity == "hard" and complexity in {"medium", "hard"}:
        score += 5  # Hard can accept medium as fallback
    elif target_complexity == "easy" and complexity in {"easy", "medium"}:
        score += 5  # Easy can accept medium as fallback

    # Role match: prefer role-specific templates (3 per file) over general (2 per file)
    roles_str = str(meta.get("target_roles", "")).lower()

    # Check if template targets specific roles vs "all employees"
    if "all employees" not in roles_str:
        # This is a role-specific template - match against job title or department
        if job and job in roles_str:
            score += 8  # Strong role match
        elif dept and dept in roles_str:
            score += 6  # Department match
        # Partial matches
        elif any(keyword in roles_str for keyword in ["finance", "accounting"] if keyword in job):
            score += 7
        elif any(keyword in roles_str for keyword in ["hr", "payroll", "benefits"] if keyword in job):
            score += 7
        elif any(keyword in roles_str for keyword in ["engineer", "developer", "devops", "it"] if keyword in job):
            score += 7
    else:
        # General template - give modest score
        score += 3

    # Novelty: strongly avoid recent templates
    recent = set(telemetry.get("last_template_ids", []) or [])
    if meta.get("id") not in recent:
        score += 4
    else:
        score -= 5  # Penalize recently used templates

    # Category bonus for finance/exec roles
    category = str(meta.get("category", "")).lower()
    if "finance" in job and ("bec" in category or "invoice" in category or "payment" in category):
        score += 2
    if any(k in job for k in ["ceo", "executive", "assistant"]) and "bec" in category:
        score += 2

    return score


def _top_k(templates, user, telemetry, k=5) -> List[Tuple[str, Dict[str, Any], int]]:
    scored: List[Tuple[str, Dict[str, Any], int]] = []
    for tid, tpl in templates.items():
        meta = dict(tpl.get("meta", {}))
        meta["id"] = meta.get("id", tid)
        score = _score_template(meta, user, telemetry)
        scored.append((tid, meta, score))
    scored.sort(key=lambda x: x[2], reverse=True)
    return scored[:k]


def _llm_rerank(candidates: List[Tuple[str, Dict[str, Any], int]], user, telemetry) -> Tuple[str, str]:
    # Prepare prompt for LLM to pick best id
    prompt = selection_prompt(
        user,
        telemetry,
        [
            {
                "id": tid,
                "title": meta.get("title", ""),
                "tags": meta.get("tags", []),
                "difficulty": meta.get("difficulty", ""),
                "h_score": score,
            }
            for tid, meta, score in candidates
        ],
    )
    messages = [
        {"role": "system", "content": "You are a concise selection assistant."},
        {"role": "user", "content": prompt},
    ]
    resp = chat(messages)
    content = (resp or {}).get("content", "").strip()
    # Best-effort parse
    chosen_id = None
    reason = None
    try:
        import json as _json

        data = _json.loads(content)
        chosen_id = data.get("id")
        reason = data.get("reason")
    except Exception:
        # fallback: try to find an id token in text
        for tid, _, _ in candidates:
            if tid in content:
                chosen_id = tid
                reason = "Selected via substring match"
                break
    return chosen_id, (reason or content or "LLM rerank applied")


def select_email(user: Dict[str, Any], telemetry: Dict[str, Any]) -> Dict[str, Any]:
    templates = load_catalog_templates()
    if not templates:
        raise RuntimeError("No templates found in mvp/templates/*.md files")

    # heuristic shortlist
    top = _top_k(templates, user, telemetry, k=5)

    # LLM rerank if key available
    use_llm = bool(os.getenv("OPENAI_API_KEY"))
    chosen_id = None
    reason = None
    if use_llm:
        chosen_id, reason = _llm_rerank(top, user, telemetry)

    if not chosen_id:
        # fallback to top heuristic
        chosen_id, chosen_meta, best_score = top[0]
        reason = f"heuristic score={best_score} (fallback)"
    else:
        # find meta
        matched = [m for tid, m, _ in top if tid == chosen_id]
        if matched:
            chosen_meta = matched[0]
        else:
            chosen_meta = dict(templates[chosen_id]["meta"]) if chosen_id in templates else dict(top[0][1])
        best_score = next((s for tid, _, s in top if tid == chosen_id), 0)

    tpl = templates.get(chosen_id, templates[top[0][0]])
    meta = dict(tpl.get("meta", {}))
    meta["id"] = meta.get("id", chosen_id)
    subject = tpl.get("subject") or meta.get("title", meta["id"])  # from catalog
    body = tpl.get("body", "")

    # Build substitution map for [PLACEHOLDERS]
    def user_first_last(name: str):
        parts = (name or "").split()
        return (parts[0] if parts else "", parts[-1] if len(parts) > 1 else "")

    import random, datetime

    first, last = user_first_last(user.get("name", ""))
    company = user.get("company_name") or "Acme Corp"
    email = user.get("email") or "user@example.com"
    dept = user.get("department") or (user.get("job_title", "").split(" ")[0] or "General")
    emp_id = user.get("employee_id") or "E00001"
    manager = user.get("manager_name") or "Your Manager"
    ceo_name = user.get("ceo_name") or "CEO"
    contract_type = "Service" if "finance" in (user.get("job_title"," ").lower()) else "NDA"
    partner_company = random.choice(["Globex", "Initech", "Umbrella Corp", "Wayne Enterprises"])  # noqa: S311
    partner_contact = random.choice(["Taylor Brooks", "Morgan Diaz", "Riley Park"])  # noqa: S311
    partner_email = f"{partner_contact.split()[0].lower()}@{partner_company.replace(' ', '').lower()}.com"
    recent_ts = (datetime.datetime.utcnow() - datetime.timedelta(minutes=random.randint(5, 120))).strftime("%Y-%m-%d %H:%M UTC")  # noqa: S311
    foreign_location = random.choice(["Warsaw, PL", "Singapore", "Dublin, IE", "Santiago, CL"])  # noqa: S311
    doc_id = f"DOC-{random.randint(100000, 999999)}"  # noqa: S311

    substitutions = {
        "FIRST_NAME": first,
        "LAST_NAME": last,
        "EMAIL": email,
        "COMPANY_NAME": company,
        "USER_TITLE": user.get("job_title", ""),
        "DEPARTMENT": dept,
        "EMPLOYEE_ID": emp_id,
        "MANAGER_NAME": manager,
        "CEO_NAME": ceo_name,
        "RECENT_TIMESTAMP": recent_ts,
        "FOREIGN_LOCATION": foreign_location,
        "REALISTIC_PARTNER_COMPANY": partner_company,
        "CONTRACT_TYPE": contract_type,
        "PARTNER_CONTACT_NAME": partner_contact,
        "PARTNER_EMAIL": partner_email,
        "DOC_ID": doc_id,
    }

    # Handle [DATE + X days]
    import re

    def replace_dates(text: str) -> str:
        def repl(m):
            try:
                days = int(m.group(1))
            except Exception:
                days = 0
            dt = (datetime.datetime.utcnow() + datetime.timedelta(days=days)).date()
            return dt.isoformat()

        return re.sub(r"\[DATE\s*\+\s*(\d+)\s*days\]", repl, text)

    def apply_subs(text: str) -> str:
        text = replace_dates(text)
        for k, v in substitutions.items():
            text = text.replace(f"[{k}]", str(v))
        # USER_ID special-case
        text = text.replace("[USER_ID]", user.get("id", "u_000"))
        return text

    subject_filled = apply_subs(subject)
    body_filled = apply_subs(body)

    return {
        "template_id": meta.get("id", chosen_id),
        "subject": subject_filled,
        "body_md": body_filled,
        "substitutions": substitutions,
        "rationale": reason or f"heuristic score={best_score}",
    }
