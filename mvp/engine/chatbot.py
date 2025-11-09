from pathlib import Path
from typing import List, Tuple
from ..ai.openai_client import chat
from ..ai.prompts import qa_prompt

MODULES_DIR = Path(__file__).resolve().parents[1] / "modules"


def _load_modules() -> List[Tuple[str, str]]:
    items = []
    for p in sorted(MODULES_DIR.glob("*.md")):
        items.append((p.stem, p.read_text(encoding="utf-8")))
    return items


def _score(text: str, q: str) -> int:
    ql = q.lower()
    score = 0
    for tok in set(ql.split()):
        if tok and tok in text.lower():
            score += 1
    return score


def answer(question: str) -> str:
    modules = _load_modules()
    if not modules:
        return "No training modules available."
    top = sorted(modules, key=lambda t: _score(t[1], question), reverse=True)[:2]
    context = "\n\n".join(t[1] for t in top)
    prompt = qa_prompt(question, context)
    resp = chat([
        {"role": "system", "content": "You are a helpful security training assistant."},
        {"role": "user", "content": prompt},
    ])
    return (resp or {}).get("content", "I don't know based on the provided materials.")

