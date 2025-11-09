"""LLM prompts for Module Selector Agent nodes.

Each prompt is carefully engineered to extract specific intelligence
from the LLM at different stages of the decision process.
"""

import json
from typing import Dict, Any, List


def failure_analysis_prompt(
    user_profile: Dict[str, Any],
    clicked_email: Dict[str, Any]
) -> str:
    """Generate prompt for Node 1: Analyze Failure Pattern.

    Args:
        user_profile: User's job title, department, etc.
        clicked_email: Template metadata and content

    Returns:
        Prompt string for LLM
    """
    return f"""You are a cybersecurity expert analyzing a phishing simulation failure.

USER PROFILE:
- Name: {user_profile.get('name', 'Unknown')}
- Job Title: {user_profile.get('job_title', 'Unknown')}
- Department: {user_profile.get('department', 'Unknown')}
- Company: {user_profile.get('company_name', 'Unknown')}

PHISHING EMAIL CLICKED:
- Template ID: {clicked_email.get('template_id', 'Unknown')}
- Subject: {clicked_email.get('subject', 'Unknown')}
- Category: {clicked_email.get('category', 'Unknown')}
- Complexity: {clicked_email.get('complexity', 'Unknown')}
- Target Roles: {clicked_email.get('target_roles', 'Unknown')}

TASK:
Analyze what tactics were used in this phishing email and why the user fell for it.

Return a JSON object with:
{{
  "attack_category": "Primary attack type (BEC, Credential Harvesting, Malware, etc.)",
  "tactics_used": ["list", "of", "specific", "tactics", "like", "urgency", "authority", "link"],
  "complexity_level": "Easy|Medium|Hard|Very Hard",
  "target_role": "Who this email was designed to target",
  "key_weaknesses": ["What specific red flags the user missed"],
  "reasoning": "2-3 sentence explanation of the attack and why it worked"
}}

Focus on:
1. What social engineering tactics were employed (urgency, authority, fear, greed)?
2. What technical indicators were present (suspicious URLs, fake login pages, etc.)?
3. Why someone in this role might find this email convincing?
4. What specific knowledge gaps allowed this click to happen?

BE SPECIFIC. Don't just say "urgency" - explain HOW urgency was used.
"""


def gap_analysis_prompt(
    user_profile: Dict[str, Any],
    user_history: Dict[str, Any],
    failure_analysis: Dict[str, Any],
    clicked_email: Dict[str, Any]
) -> str:
    """Generate prompt for Node 2: Identify Knowledge Gaps.

    Args:
        user_profile: User's profile
        user_history: Historical click/report/module data
        failure_analysis: Results from Node 1
        clicked_email: Email that was clicked

    Returns:
        Prompt string for LLM
    """
    previous_clicks = user_history.get('previous_clicks', [])
    modules_assigned = user_history.get('modules_assigned', [])
    modules_completed = user_history.get('modules_completed', [])
    total_clicks = user_history.get('total_clicks', 0)
    total_reports = user_history.get('total_reports', 0)

    # Build click pattern summary
    if previous_clicks:
        click_summary = "\n".join([
            f"  - {click.get('category', 'Unknown')} ({click.get('clicked_at', 'Unknown')})"
            for click in previous_clicks[-5:]  # Last 5 clicks
        ])
    else:
        click_summary = "  (This is the first click)"

    return f"""You are a cybersecurity training advisor analyzing a user's learning needs.

USER PROFILE:
- Job Title: {user_profile.get('job_title', 'Unknown')}
- Department: {user_profile.get('department', 'Unknown')}
- Role Risk Level: {_assess_role_risk(user_profile)}

CURRENT FAILURE:
{json.dumps(failure_analysis, indent=2)}

USER HISTORY:
- Total Phishing Emails Sent: {user_history.get('total_sent', 0)}
- Total Clicks: {total_clicks}
- Total Reports (successful catches): {total_reports}
- Click Rate: {(total_clicks / max(user_history.get('total_sent', 1), 1) * 100):.1f}%

Recent Clicks:
{click_summary}

Modules Previously Assigned: {len(modules_assigned)}
{json.dumps([m.get('module_id') for m in modules_assigned], indent=2) if modules_assigned else '[]'}

Modules Completed: {len(modules_completed)}
{json.dumps(modules_completed, indent=2) if modules_completed else '[]'}

TASK:
Analyze this user's knowledge gaps and learning needs.

Return a JSON object with:
{{
  "primary_weakness": "The #1 knowledge gap (be specific)",
  "secondary_weakness": "The #2 knowledge gap (if applicable)",
  "pattern": "Is this a new issue or a repeated failure? Explain the pattern.",
  "risk_level": "low|medium|high|critical (based on role + failure pattern)",
  "trend": "improving|stable|declining (based on history)",
  "recommendation": "What should happen next? (immediate training, manager notification, etc.)",
  "reasoning": "3-4 sentence analysis explaining your assessment"
}}

Consider:
1. **Pattern Recognition**: Is this user clicking similar types of emails repeatedly?
2. **Role-Specific Risk**: Finance/HR/Exec roles clicking BEC emails = CRITICAL
3. **Learning Effectiveness**: Have assigned modules been completed? Did they help?
4. **Escalation Triggers**:
   - 3+ clicks same category = systemic gap
   - Finance/HR + BEC/wire transfer = immediate escalation
   - 5+ clicks total = needs intervention
5. **Improvement Trend**: Are they getting better or worse over time?

BE HONEST. If this user needs manager notification or is high-risk, say so.
"""


def module_ranking_prompt(
    failure_analysis: Dict[str, Any],
    gap_analysis: Dict[str, Any],
    available_modules: List[Dict[str, Any]],
    user_history: Dict[str, Any]
) -> str:
    """Generate prompt for Node 3: Rank Modules by Relevance.

    Args:
        failure_analysis: Analysis from Node 1
        gap_analysis: Gap analysis from Node 2
        available_modules: All available modules with metadata
        user_history: User's learning history

    Returns:
        Prompt string for LLM
    """
    modules_completed = [m.get('module_id') for m in user_history.get('modules_completed', [])]

    # Format modules for LLM
    modules_list = []
    for mod in available_modules:
        modules_list.append({
            "module_id": mod.get('id'),
            "title": mod.get('title'),
            "difficulty": mod.get('difficulty'),
            "tags": mod.get('tags', []),
            "time_minutes": mod.get('estimated_time_minutes'),
            "prerequisites": mod.get('prerequisites', []),
            "completed": mod.get('id') in modules_completed
        })

    return f"""You are a learning path optimizer for cybersecurity training.

FAILURE ANALYSIS:
{json.dumps(failure_analysis, indent=2)}

GAP ANALYSIS:
{json.dumps(gap_analysis, indent=2)}

AVAILABLE MODULES:
{json.dumps(modules_list, indent=2)}

TASK:
Score each module based on how relevant it is for addressing this user's specific weaknesses.

Return a JSON array of scored modules:
[
  {{
    "module_id": "module-slug",
    "module_title": "Module Title",
    "relevance_score": 0-100 (100 = perfect match, 0 = not relevant),
    "matches_weakness": true/false,
    "prerequisite_met": true/false,
    "already_completed": true/false,
    "reasoning": "1-2 sentences explaining the score"
  }},
  ...
]

SCORING CRITERIA (in priority order):

1. **Direct Weakness Match (0-40 points)**:
   - Modules that directly address primary_weakness: +40 points
   - Modules that address secondary_weakness: +25 points
   - Example: If weakness is "BEC tactics", bec-awareness module gets +40

2. **Tactics Coverage (0-30 points)**:
   - Module covers tactics_used from failure_analysis: +30 points
   - Partial coverage: +15 points
   - Example: If tactics include "urgency", pressure-tactics module gets +30

3. **Difficulty Appropriateness (0-15 points)**:
   - Module difficulty matches user's level: +15 points
   - Too easy or too hard: +5 points
   - Example: Beginner user → beginner modules get +15

4. **Prerequisites Met (0-10 points)**:
   - All prerequisites completed: +10 points
   - Some prerequisites missing: +5 points
   - Prerequisites not met: 0 points

5. **Novelty (0-5 points)**:
   - Never assigned before: +5 points
   - Assigned but not completed: +3 points
   - Already completed: -50 points (PENALTY!)

IMPORTANT:
- Modules already completed should score NEGATIVE (they're not relevant anymore)
- Modules with unmet prerequisites should score lower
- Don't just assign everything - be selective
- Prioritize modules that address the SPECIFIC failure that just happened

Score ALL modules, then return the complete list sorted by relevance_score (highest first).
"""


def assignment_generation_prompt(
    gap_analysis: Dict[str, Any],
    module_scores: List[Dict[str, Any]],
    user_profile: Dict[str, Any]
) -> str:
    """Generate prompt for Node 4: Generate Final Assignments.

    Args:
        gap_analysis: Gap analysis from Node 2
        module_scores: Scored modules from Node 3
        user_profile: User profile

    Returns:
        Prompt string for LLM
    """
    # Top 5 modules
    top_modules = sorted(module_scores, key=lambda x: x.get('relevance_score', 0), reverse=True)[:5]

    return f"""You are creating a personalized learning plan for a phishing simulation failure.

GAP ANALYSIS:
{json.dumps(gap_analysis, indent=2)}

TOP RANKED MODULES:
{json.dumps(top_modules, indent=2)}

USER INFO:
- Job Title: {user_profile.get('job_title', 'Unknown')}
- Department: {user_profile.get('department', 'Unknown')}

TASK:
Create the final learning assignments. Select 1-3 modules maximum.

Return a JSON object with:
{{
  "assignments": [
    {{
      "module_id": "module-slug",
      "priority": "critical|high|medium|low",
      "sections": ["section-id-1", "section-id-2"],  # Can be ["all"] or specific sections
      "reason": "1-2 sentences explaining why THIS module for THIS user",
      "estimated_time_minutes": number,
      "due_date": "YYYY-MM-DD"  # 7 days from now for critical, 14 for high, 30 for medium
    }}
  ],
  "learning_path": {{
    "current_stage": "beginner|intermediate|advanced",
    "next_milestone": "What they need to achieve next",
    "total_modules_needed": number,
    "progress_percentage": 0-100,
    "estimated_completion_days": number
  }}
}}

ASSIGNMENT RULES:

1. **Number of Modules**:
   - Critical risk: Assign 2-3 modules (immediate + supporting)
   - High risk: Assign 1-2 modules
   - Medium risk: Assign 1 module
   - Low risk: Assign 1 module

2. **Priority Levels**:
   - **Critical**: Primary weakness is job-critical (Finance + BEC, HR + credential harvesting)
   - **High**: Secondary weakness or repeated pattern
   - **Medium**: First-time failure, lower-risk role
   - **Low**: Optional/supplementary training

3. **Section Selection**:
   - For critical priority: Assign ALL sections (["all"])
   - For high priority: Assign most relevant 2-3 sections
   - For medium/low: Assign 1-2 sections

4. **Due Dates**:
   - Critical: 7 days
   - High: 14 days
   - Medium: 21 days
   - Low: 30 days

5. **Module Order**:
   - Start with foundational modules (if needed)
   - Progress to specific weakness modules
   - Order by priority (critical first)

LEARNING PATH ASSESSMENT:
- Beginner: <3 modules completed, clicking basic emails
- Intermediate: 3-6 modules completed, clicking intermediate emails
- Advanced: 6+ modules completed, only clicking sophisticated emails

Be SPECIFIC in the "reason" field - explain exactly why THIS module addresses THIS user's gap.
"""


def _assess_role_risk(user_profile: Dict[str, Any]) -> str:
    """Helper to assess role-based risk level."""
    job_title = (user_profile.get('job_title', '') or '').lower()
    department = (user_profile.get('department', '') or '').lower()

    high_risk_keywords = ['finance', 'accounting', 'payroll', 'hr', 'ceo', 'cfo', 'exec', 'executive']

    for keyword in high_risk_keywords:
        if keyword in job_title or keyword in department:
            return "High"

    return "Medium"
