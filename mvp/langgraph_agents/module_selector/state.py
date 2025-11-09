"""State schema for Module Selector Agent.

Defines the state structure that flows through the LangGraph nodes.
"""

from typing import TypedDict, List, Dict, Any, Optional


class ModuleSelectorState(TypedDict, total=False):
    """State for the Module Selector Agent.

    This state is passed through each node in the graph, with each node
    reading from and writing to specific fields.
    """

    # ============ INPUTS (provided by caller) ============
    user_id: str
    """User ID who clicked the phishing email"""

    user_profile: Dict[str, Any]
    """User profile with job_title, department, company info"""

    clicked_email: Dict[str, Any]
    """Details of the phishing email that was clicked"""

    user_history: Dict[str, Any]
    """User's phishing/learning history"""

    available_modules: List[Dict[str, Any]]
    """List of all available learning modules with metadata"""

    # ============ INTERMEDIATE (computed by nodes) ============
    failure_analysis: Optional[Dict[str, Any]]
    """Analysis of what tactics were used in the phishing email

    Structure:
    {
        "attack_category": str,  # BEC, Credential Harvesting, etc.
        "tactics_used": List[str],  # urgency, authority, link, etc.
        "complexity_level": str,  # Easy, Medium, Hard, Very Hard
        "target_role": str,  # Finance, HR, IT, etc.
        "key_weaknesses": List[str],  # What the user failed to spot
        "reasoning": str  # LLM explanation
    }
    """

    gap_analysis: Optional[Dict[str, Any]]
    """Knowledge gaps identified from user history

    Structure:
    {
        "primary_weakness": str,  # Main knowledge gap
        "secondary_weakness": str,  # Secondary gap
        "pattern": str,  # Is this a repeated failure?
        "risk_level": str,  # low, medium, high, critical
        "trend": str,  # improving, stable, declining
        "recommendation": str,  # What should happen
        "reasoning": str  # LLM explanation
    }
    """

    module_scores: Optional[List[Dict[str, Any]]]
    """Scored and ranked modules by relevance

    Structure (list of):
    {
        "module_id": str,
        "module_title": str,
        "relevance_score": int,  # 0-100
        "matches_weakness": bool,
        "prerequisite_met": bool,
        "already_completed": bool,
        "reasoning": str
    }
    """

    # ============ OUTPUTS (final result) ============
    assignments: List[Dict[str, Any]]
    """Final module assignments

    Structure (list of):
    {
        "module_id": str,
        "priority": str,  # critical, high, medium, low
        "sections": List[str],  # Specific sections to complete
        "reason": str,  # Why this module was assigned
        "estimated_time_minutes": int,
        "due_date": str  # ISO format
    }
    """

    learning_path: Optional[Dict[str, Any]]
    """User's learning journey information

    Structure:
    {
        "current_stage": str,  # beginner, intermediate, advanced
        "next_milestone": str,  # What they need to achieve next
        "total_modules_needed": int,
        "progress_percentage": int,  # 0-100
        "estimated_completion_days": int
    }
    """

    # ============ METADATA ============
    agent_version: str
    """Version of the agent for tracking"""

    processing_time_ms: Optional[int]
    """How long the agent took to process"""

    error: Optional[str]
    """Error message if something went wrong"""
