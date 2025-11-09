"""LangGraph graph definition for Module Selector Agent.

This module defines the state machine that orchestrates the 4-node
intelligent module selection process.
"""

import logging
from typing import Dict, Any
from datetime import datetime
import time

try:
    from langgraph.graph import StateGraph, END
except ImportError:
    # Fallback if langgraph not installed - will raise error when actually used
    StateGraph = None
    END = "END"
    logging.warning("LangGraph not installed - agent will not work")

from .state import ModuleSelectorState
from .nodes import (
    analyze_failure_pattern,
    identify_knowledge_gaps,
    rank_modules,
    generate_assignments
)

logger = logging.getLogger(__name__)


def create_module_selector_graph():
    """Create and compile the Module Selector Agent graph.

    The graph flows through 4 nodes:
    1. analyze_failure_pattern - Analyze what tactics were used
    2. identify_knowledge_gaps - Find user's learning needs
    3. rank_modules - Score modules by relevance
    4. generate_assignments - Create final assignments

    Returns:
        Compiled LangGraph graph ready to invoke
    """
    if StateGraph is None:
        raise ImportError(
            "LangGraph is not installed. Install with: pip install langgraph langchain-core langchain-openai"
        )

    # Create the graph
    workflow = StateGraph(ModuleSelectorState)

    # Add nodes
    workflow.add_node("analyze_failure", analyze_failure_pattern)
    workflow.add_node("identify_gaps", identify_knowledge_gaps)
    workflow.add_node("rank_modules", rank_modules)
    workflow.add_node("generate_assignments", generate_assignments)

    # Define the flow (linear pipeline)
    workflow.set_entry_point("analyze_failure")
    workflow.add_edge("analyze_failure", "identify_gaps")
    workflow.add_edge("identify_gaps", "rank_modules")
    workflow.add_edge("rank_modules", "generate_assignments")
    workflow.add_edge("generate_assignments", END)

    # Compile the graph
    app = workflow.compile()

    return app


def invoke_module_selector(
    user_id: str,
    user_profile: Dict[str, Any],
    clicked_email: Dict[str, Any],
    user_history: Dict[str, Any],
    available_modules: list
) -> Dict[str, Any]:
    """High-level function to invoke the Module Selector Agent.

    Args:
        user_id: User ID
        user_profile: User profile dict
        clicked_email: Clicked email template details
        user_history: User's learning/click history
        available_modules: All available modules

    Returns:
        Dict with assignments, gap_analysis, learning_path, and metadata
    """
    start_time = time.time()
    logger.info(f"Invoking Module Selector Agent for user {user_id}")

    try:
        # Create the graph
        graph = create_module_selector_graph()

        # Prepare initial state
        initial_state: ModuleSelectorState = {
            "user_id": user_id,
            "user_profile": user_profile,
            "clicked_email": clicked_email,
            "user_history": user_history,
            "available_modules": available_modules,
            "agent_version": "1.0.0",
            "failure_analysis": None,
            "gap_analysis": None,
            "module_scores": None,
            "assignments": [],
            "learning_path": None,
            "processing_time_ms": None,
            "error": None
        }

        # Invoke the graph
        final_state = graph.invoke(initial_state)

        # Calculate processing time
        processing_time_ms = int((time.time() - start_time) * 1000)
        final_state['processing_time_ms'] = processing_time_ms

        logger.info(f"Module Selector completed in {processing_time_ms}ms")
        logger.info(f"Assigned {len(final_state.get('assignments', []))} modules")

        # Return the important parts
        return {
            "assignments": final_state.get('assignments', []),
            "gap_analysis": final_state.get('gap_analysis', {}),
            "learning_path": final_state.get('learning_path', {}),
            "failure_analysis": final_state.get('failure_analysis', {}),  # Useful for debugging
            "processing_time_ms": processing_time_ms,
            "agent_version": final_state.get('agent_version'),
            "error": final_state.get('error')
        }

    except Exception as e:
        processing_time_ms = int((time.time() - start_time) * 1000)
        logger.error(f"Error in Module Selector Agent: {e}", exc_info=True)

        # Return error response
        return {
            "assignments": [],
            "gap_analysis": {
                "primary_weakness": "General phishing awareness",
                "risk_level": "medium",
                "trend": "unknown",
                "recommendation": "Assign foundational training (fallback due to error)",
                "reasoning": f"Error during agent execution: {str(e)}"
            },
            "learning_path": {
                "current_stage": "beginner",
                "next_milestone": "Complete assigned module",
                "total_modules_needed": 1,
                "progress_percentage": 0
            },
            "failure_analysis": {
                "attack_category": "Unknown",
                "tactics_used": [],
                "reasoning": f"Error during analysis: {str(e)}"
            },
            "processing_time_ms": processing_time_ms,
            "agent_version": "1.0.0",
            "error": str(e)
        }


# For testing/debugging: visualize the graph
def visualize_graph():
    """Generate a visualization of the graph structure.

    Useful for documentation and debugging.
    """
    try:
        graph = create_module_selector_graph()

        # LangGraph graphs can be visualized
        # This would require mermaid or graphviz
        print("Graph structure:")
        print("  Entry: analyze_failure")
        print("  analyze_failure → identify_gaps")
        print("  identify_gaps → rank_modules")
        print("  rank_modules → generate_assignments")
        print("  generate_assignments → END")

    except Exception as e:
        logger.error(f"Could not visualize graph: {e}")
