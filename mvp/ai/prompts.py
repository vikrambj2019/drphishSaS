def selection_prompt(user, telemetry, candidates):
    cand_lines = []
    for c in candidates:
        cand_lines.append(
            f"- id: {c['id']} | title: {c.get('title','')} | tags: {c.get('tags', [])} | difficulty: {c.get('difficulty','')} | h_score: {c.get('h_score',0)}"
        )
    return (
        "You are selecting a phishing template for training. "
        "Pick the single best candidate id based on job_title, prior clicks, and novelty. "
        "Respond in JSON: {\"id\": \"<template_id>\", \"reason\": \"<why>\"}.\n\n"
        f"User: name={user.get('name')} job_title={user.get('job_title')} clicks={telemetry.get('previous_clicks',0)} last={telemetry.get('last_template_ids', [])}\n"
        "Candidates:\n" + "\n".join(cand_lines)
    )


def thank_you_prompt(first_name: str, title: str) -> str:
    return (
        f"Write a short thank-you to {first_name or 'the employee'} for reporting a simulated phishing email titled '{title}'. "
        "1-2 sentences. Reinforce best practices and appreciation."
    )


def qa_prompt(question: str, context: str) -> str:
    return (
        "Answer the user's question using ONLY the provided training context. "
        "If the answer isn't in the context, say you don't know. Be concise.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )


def educational_feedback_prompt(user_name: str, subject: str, body: str, template_meta: dict) -> str:
    """Generate a prompt for creating point-of-click educational feedback."""
    category = template_meta.get("category", "phishing")
    complexity = template_meta.get("complexity", "medium")

    return f"""You are a cybersecurity trainer providing immediate, specific feedback to an employee who just clicked on a simulated phishing email.

EMPLOYEE: {user_name}
PHISHING EMAIL THEY CLICKED:

Subject: {subject}

Body:
{body}

TEMPLATE INFO:
- Category: {category}
- Complexity: {complexity}

YOUR TASK:
Analyze this specific email and write a clear, educational response that:

1. **Opens with empathy** - Acknowledge this was realistic and tricky
2. **Identifies 3-5 specific red flags** they should have noticed:
   - Suspicious sender email address (be specific about the domain)
   - Unusual urgency or pressure tactics
   - Spelling/grammar issues (if present)
   - Suspicious links or URLs (analyze the actual URLs in the email)
   - Unusual requests (money, credentials, personal info)
   - Missing security indicators
   - Impersonation tactics

3. **Explains the social engineering tactic** used in THIS email
4. **Provides actionable tips** for similar emails in the future
5. **Ends with encouragement** - learning opportunity, not punishment

FORMAT:
Write as a professional but friendly email. Use bullet points for red flags. Keep it under 300 words.
Be SPECIFIC to THIS email - don't give generic advice. Point out actual text, URLs, or patterns from the email above.

TONE: Educational, supportive, specific, actionable."""

