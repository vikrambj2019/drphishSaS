"""Agent nodes for Module Selector.

Each node is a function that:
1. Reads from the state
2. Performs LLM reasoning
3. Writes results back to the state
"""

import json
import logging
from typing import Dict, Any
from datetime import datetime

from mvp.ai.openai_client import chat
from .state import ModuleSelectorState
from .prompts import (
    failure_analysis_prompt,
    gap_analysis_prompt,
    module_ranking_prompt,
    assignment_generation_prompt
)
from .tools import calculate_due_date

logger = logging.getLogger(__name__)


def analyze_failure_pattern(state: ModuleSelectorState) -> ModuleSelectorState:
    """Node 1: Analyze the phishing email failure pattern.

    Examines the clicked email to identify:
    - Attack category (BEC, credential harvesting, etc.)
    - Tactics used (urgency, authority, links, etc.)
    - Complexity level
    - Key weaknesses exploited

    Args:
        state: Current agent state

    Returns:
        Updated state with failure_analysis populated
    """
    logger.info(f"[Node 1] Analyzing failure pattern for user {state['user_id']}")

    try:
        # Build prompt
        prompt = failure_analysis_prompt(
            user_profile=state['user_profile'],
            clicked_email=state['clicked_email']
        )

        # Call LLM
        messages = [
            {"role": "system", "content": "You are a cybersecurity expert analyzing phishing attacks. Always respond with valid JSON."},
            {"role": "user", "content": prompt}
        ]

        response = chat(messages, temperature=0.3)  # Lower temperature for more consistent analysis
        content = response.get('content', '').strip()

        # Parse JSON response
        try:
            failure_analysis = json.loads(content)
        except json.JSONDecodeError:
            # LLM didn't return valid JSON - extract it
            logger.warning("LLM response was not valid JSON, attempting extraction")
            failure_analysis = _extract_json_from_text(content)

        # Validate required fields
        required_fields = ['attack_category', 'tactics_used', 'complexity_level', 'key_weaknesses', 'reasoning']
        for field in required_fields:
            if field not in failure_analysis:
                logger.warning(f"Missing field {field} in failure_analysis, using default")
                failure_analysis[field] = "Unknown" if field != 'tactics_used' and field != 'key_weaknesses' else []

        state['failure_analysis'] = failure_analysis
        logger.info(f"[Node 1] Analysis complete: {failure_analysis.get('attack_category')}")

    except Exception as e:
        logger.error(f"[Node 1] Error in failure analysis: {e}")
        state['failure_analysis'] = {
            "attack_category": "Unknown",
            "tactics_used": ["unknown"],
            "complexity_level": state['clicked_email'].get('complexity', 'Medium'),
            "key_weaknesses": ["Unable to analyze"],
            "reasoning": f"Error during analysis: {str(e)}"
        }
        state['error'] = f"Node 1 error: {str(e)}"

    return state


def identify_knowledge_gaps(state: ModuleSelectorState) -> ModuleSelectorState:
    """Node 2: Identify user's knowledge gaps from history.

    Analyzes user's click history, module completion, and current failure
    to identify systemic knowledge gaps and training needs.

    Args:
        state: Current agent state

    Returns:
        Updated state with gap_analysis populated
    """
    logger.info(f"[Node 2] Identifying knowledge gaps for user {state['user_id']}")

    try:
        # Build prompt
        prompt = gap_analysis_prompt(
            user_profile=state['user_profile'],
            user_history=state['user_history'],
            failure_analysis=state['failure_analysis'],
            clicked_email=state['clicked_email']
        )

        # Call LLM
        messages = [
            {"role": "system", "content": "You are a cybersecurity training advisor analyzing learning needs. Always respond with valid JSON."},
            {"role": "user", "content": prompt}
        ]

        response = chat(messages, temperature=0.4)
        content = response.get('content', '').strip()

        # Parse JSON response
        try:
            gap_analysis = json.loads(content)
        except json.JSONDecodeError:
            logger.warning("LLM response was not valid JSON, attempting extraction")
            gap_analysis = _extract_json_from_text(content)

        # Validate required fields
        required_fields = ['primary_weakness', 'risk_level', 'trend', 'recommendation', 'reasoning']
        for field in required_fields:
            if field not in gap_analysis:
                logger.warning(f"Missing field {field} in gap_analysis")
                gap_analysis[field] = "Unknown"

        state['gap_analysis'] = gap_analysis
        logger.info(f"[Node 2] Gap analysis complete: {gap_analysis.get('primary_weakness')}, Risk: {gap_analysis.get('risk_level')}")

    except Exception as e:
        logger.error(f"[Node 2] Error in gap analysis: {e}")
        state['gap_analysis'] = {
            "primary_weakness": "General phishing awareness",
            "secondary_weakness": None,
            "pattern": "Unable to determine pattern",
            "risk_level": "medium",
            "trend": "stable",
            "recommendation": "Assign foundational training",
            "reasoning": f"Error during analysis: {str(e)}"
        }
        state['error'] = f"Node 2 error: {str(e)}"

    return state


def rank_modules(state: ModuleSelectorState) -> ModuleSelectorState:
    """Node 3: Score and rank modules by relevance.

    Evaluates each available module against the user's specific weaknesses
    and assigns a relevance score.

    Args:
        state: Current agent state

    Returns:
        Updated state with module_scores populated
    """
    logger.info(f"[Node 3] Ranking modules for user {state['user_id']}")

    try:
        # Build prompt
        prompt = module_ranking_prompt(
            failure_analysis=state['failure_analysis'],
            gap_analysis=state['gap_analysis'],
            available_modules=state['available_modules'],
            user_history=state['user_history']
        )

        # Call LLM
        messages = [
            {"role": "system", "content": "You are a learning path optimizer. Always respond with a valid JSON array of scored modules."},
            {"role": "user", "content": prompt}
        ]

        response = chat(messages, temperature=0.3)
        content = response.get('content', '').strip()

        # Parse JSON response
        try:
            module_scores = json.loads(content)
            if not isinstance(module_scores, list):
                # LLM returned an object instead of array
                if isinstance(module_scores, dict) and 'modules' in module_scores:
                    module_scores = module_scores['modules']
                else:
                    raise ValueError("Response is not a list")
        except (json.JSONDecodeError, ValueError):
            logger.warning("LLM response was not valid JSON array, attempting extraction")
            module_scores = _extract_json_array_from_text(content)

        # Validate module scores
        if not module_scores:
            logger.warning("No module scores returned, using fallback")
            module_scores = _fallback_module_scoring(
                state['available_modules'],
                state['failure_analysis'],
                state['user_history']
            )

        # Sort by relevance_score (descending)
        module_scores.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)

        state['module_scores'] = module_scores
        logger.info(f"[Node 3] Ranked {len(module_scores)} modules, top: {module_scores[0].get('module_id') if module_scores else 'none'}")

    except Exception as e:
        logger.error(f"[Node 3] Error in module ranking: {e}")
        # Fallback to simple scoring
        state['module_scores'] = _fallback_module_scoring(
            state['available_modules'],
            state['failure_analysis'],
            state['user_history']
        )
        state['error'] = f"Node 3 error: {str(e)}"

    return state


def generate_assignments(state: ModuleSelectorState) -> ModuleSelectorState:
    """Node 4: Generate final module assignments.

    Selects the top 1-3 modules and creates structured assignments with
    priority, sections, due dates, and rationale.

    Args:
        state: Current agent state

    Returns:
        Updated state with assignments and learning_path populated
    """
    logger.info(f"[Node 4] Generating assignments for user {state['user_id']}")

    try:
        # Build prompt
        prompt = assignment_generation_prompt(
            gap_analysis=state['gap_analysis'],
            module_scores=state['module_scores'],
            user_profile=state['user_profile']
        )

        # Call LLM
        messages = [
            {"role": "system", "content": "You are a personalized learning plan creator. Always respond with valid JSON."},
            {"role": "user", "content": prompt}
        ]

        response = chat(messages, temperature=0.4)
        content = response.get('content', '').strip()

        # Parse JSON response
        try:
            result = json.loads(content)
        except json.JSONDecodeError:
            logger.warning("LLM response was not valid JSON, attempting extraction")
            result = _extract_json_from_text(content)

        # Extract assignments and learning path
        assignments = result.get('assignments', [])
        learning_path = result.get('learning_path', {})

        # Validate and enrich assignments
        for assignment in assignments:
            # Ensure required fields
            if 'module_id' not in assignment:
                logger.warning("Assignment missing module_id, skipping")
                continue

            # Calculate due date if not provided
            if 'due_date' not in assignment or not assignment['due_date']:
                priority = assignment.get('priority', 'medium')
                assignment['due_date'] = calculate_due_date(priority)

            # Default sections to ["all"] if not specified
            if 'sections' not in assignment or not assignment['sections']:
                assignment['sections'] = ["all"]

            # Add user_id and timestamp
            assignment['user_id'] = state['user_id']
            assignment['assigned_at'] = datetime.utcnow().isoformat()
            assignment['status'] = 'pending'

        state['assignments'] = assignments
        state['learning_path'] = learning_path

        logger.info(f"[Node 4] Generated {len(assignments)} assignments")

    except Exception as e:
        logger.error(f"[Node 4] Error generating assignments: {e}")
        # Fallback: assign top module
        state['assignments'] = _fallback_assignment(state)
        state['learning_path'] = {
            "current_stage": "beginner",
            "next_milestone": "Complete assigned module",
            "total_modules_needed": 1,
            "progress_percentage": 0
        }
        state['error'] = f"Node 4 error: {str(e)}"

    return state


# ============ Helper Functions ============

def _extract_json_from_text(text: str) -> Dict[str, Any]:
    """Extract JSON object from LLM text response."""
    # Try to find JSON object in text
    start = text.find('{')
    end = text.rfind('}') + 1

    if start != -1 and end > start:
        try:
            return json.loads(text[start:end])
        except json.JSONDecodeError:
            pass

    return {}


def _extract_json_array_from_text(text: str) -> list:
    """Extract JSON array from LLM text response."""
    # Try to find JSON array in text
    start = text.find('[')
    end = text.rfind(']') + 1

    if start != -1 and end > start:
        try:
            return json.loads(text[start:end])
        except json.JSONDecodeError:
            pass

    return []


def _fallback_module_scoring(
    available_modules: list,
    failure_analysis: Dict[str, Any],
    user_history: Dict[str, Any]
) -> list:
    """Simple fallback module scoring if LLM fails."""
    logger.warning("Using fallback module scoring")

    completed_modules = [m.get('module_id') for m in user_history.get('modules_completed', [])]
    tactics = failure_analysis.get('tactics_used', [])

    scored = []
    for mod in available_modules:
        module_id = mod.get('id', '')
        module_tags = mod.get('tags', [])

        # Simple scoring: match tags to tactics
        score = 50  # Base score

        # Tag matching
        for tactic in tactics:
            if tactic.lower() in ' '.join(module_tags).lower():
                score += 20

        # Penalty for completed modules
        if module_id in completed_modules:
            score = -50

        scored.append({
            "module_id": module_id,
            "module_title": mod.get('title', ''),
            "relevance_score": score,
            "matches_weakness": score > 50,
            "prerequisite_met": True,
            "already_completed": module_id in completed_modules,
            "reasoning": "Fallback scoring based on tag matching"
        })

    scored.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
    return scored


def _fallback_assignment(state: ModuleSelectorState) -> list:
    """Generate fallback assignment if LLM fails."""
    logger.warning("Using fallback assignment generation")

    module_scores = state.get('module_scores', [])
    if not module_scores:
        return []

    # Just assign the top-scored module
    top_module = module_scores[0]

    return [{
        "module_id": top_module.get('module_id'),
        "priority": "high",
        "sections": ["all"],
        "reason": f"Assigned based on relevance score: {top_module.get('relevance_score')}",
        "estimated_time_minutes": 15,
        "due_date": calculate_due_date("high"),
        "user_id": state['user_id'],
        "assigned_at": datetime.utcnow().isoformat(),
        "status": "pending"
    }]
