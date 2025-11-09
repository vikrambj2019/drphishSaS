#!/usr/bin/env python3
"""
Simulation Framework for Learning Module Assignment

This script runs detailed simulations showing:
- User did this (clicked email)
- LLM reasoned this (at each node)
- Agent decided this (final assignments)

Usage:
    python -m mvp.scripts.simulate_assignment
    python -m mvp.scripts.simulate_assignment --scenario 1
    python -m mvp.scripts.simulate_assignment --output report.md
"""

import json
import sys
import time
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import argparse

# Add mvp to path
mvp_root = Path(__file__).parent.parent
sys.path.insert(0, str(mvp_root.parent))

from mvp.langgraph_agents.module_selector.graph import invoke_module_selector
from mvp.langgraph_agents.module_selector.tools import load_all_modules


def load_scenarios() -> List[Dict[str, Any]]:
    """Load test scenarios from JSON file"""
    scenarios_path = mvp_root / "scripts" / "test_scenarios.json"
    with open(scenarios_path, 'r') as f:
        data = json.load(f)
    return data.get("scenarios", [])


def format_timestamp() -> str:
    """Format current timestamp"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def print_header(text: str, level: int = 1):
    """Print formatted header"""
    if level == 1:
        print("\n" + "=" * 80)
        print(f"  {text}")
        print("=" * 80)
    elif level == 2:
        print("\n" + "-" * 80)
        print(f"  {text}")
        print("-" * 80)
    elif level == 3:
        print(f"\n>>> {text}")
    else:
        print(f"\n{text}")


def print_section(title: str, content: Any, indent: int = 0):
    """Print a formatted section"""
    prefix = "  " * indent
    print(f"{prefix}[{title}]")
    if isinstance(content, dict):
        for key, value in content.items():
            if isinstance(value, (dict, list)):
                print(f"{prefix}  {key}:")
                print_section("", value, indent + 2)
            else:
                print(f"{prefix}  {key}: {value}")
    elif isinstance(content, list):
        for i, item in enumerate(content, 1):
            if isinstance(item, dict):
                print(f"{prefix}  {i}.")
                print_section("", item, indent + 2)
            else:
                print(f"{prefix}  {i}. {item}")
    else:
        print(f"{prefix}  {content}")


def run_scenario_simulation(scenario: Dict[str, Any]) -> Dict[str, Any]:
    """
    Run a single scenario simulation and return detailed results

    Returns:
        {
            'scenario_id': str,
            'scenario_name': str,
            'user_profile': dict,
            'clicked_template': dict,
            'failure_analysis': dict,
            'gap_analysis': dict,
            'module_scores': list,
            'assignments': list,
            'learning_path': dict,
            'processing_time_ms': float,
            'expected_outcomes': dict,
            'validation': dict
        }
    """
    print_header(f"SCENARIO: {scenario['name']}", level=1)
    print(f"Description: {scenario['description']}\n")

    # 1. USER CONTEXT
    print_header("USER PROFILE", level=2)
    user = scenario['user']
    print(f"  Name: {user['name']}")
    print(f"  Email: {user['email']}")
    print(f"  Job Title: {user['job_title']}")
    print(f"  Department: {user['department']}")
    print(f"  Company: {user['company_name']}")

    print_header("USER HISTORY", level=2)
    history = scenario['user_history']
    print(f"  Total Emails Sent: {history['total_sent']}")
    print(f"  Total Clicks: {history['total_clicks']}")
    print(f"  Total Reports: {history['total_reports']}")
    print(f"  Total Successes: {history['total_successes']}")
    print(f"  Trend: {history['trend']}")
    print(f"  Improvement Rate: {history['improvement_rate']}")

    if history.get('previous_clicks'):
        print("\n  Previous Clicks:")
        for i, click in enumerate(history['previous_clicks'], 1):
            print(f"    {i}. {click['category']} ({click['template_id']}) - {click['clicked_at']}")

    if history.get('modules_completed'):
        print(f"\n  Modules Completed: {', '.join(history['modules_completed'])}")

    if history.get('modules_assigned'):
        print(f"\n  Modules Assigned (not completed): {len([m for m in history['modules_assigned'] if m.get('status') != 'completed'])}")

    # 2. CLICKED EMAIL
    print_header("CLICKED EMAIL", level=2)
    template = scenario['clicked_template']
    print(f"  Template ID: {template['template_id']}")
    print(f"  Title: {template['title']}")
    print(f"  Category: {template['category']}")
    print(f"  Complexity: {template['complexity']}")
    print(f"  Target Roles: {template['target_roles']}")
    print(f"  Subject: {template['subject']}")

    # 3. INVOKE LANGGRAPH AGENT
    print_header("INVOKING LANGGRAPH MODULE SELECTOR AGENT", level=2)
    print("  Loading available modules...")

    available_modules = load_all_modules()
    print(f"  Loaded {len(available_modules)} modules")

    print("\n  Starting 4-node LangGraph pipeline...")
    start_time = time.time()

    try:
        result = invoke_module_selector(
            user_id=user['id'],
            user_profile=user,
            clicked_email=template,
            user_history=history,
            available_modules=available_modules
        )
    except Exception as e:
        print(f"\n  ERROR: Agent invocation failed: {e}")
        import traceback
        traceback.print_exc()
        return {
            'scenario_id': scenario['id'],
            'scenario_name': scenario['name'],
            'error': str(e),
            'user_profile': user,
            'clicked_template': template
        }

    processing_time = (time.time() - start_time) * 1000
    print(f"  ✓ Agent completed in {processing_time:.2f}ms")

    # 4. NODE 1: FAILURE ANALYSIS
    print_header("NODE 1: FAILURE PATTERN ANALYSIS", level=2)
    failure_analysis = result.get('failure_analysis', {})
    if failure_analysis:
        print("  LLM Reasoning:")
        print(f"    Attack Category: {failure_analysis.get('attack_category', 'N/A')}")
        print(f"    Complexity Assessment: {failure_analysis.get('complexity_assessment', 'N/A')}")

        tactics = failure_analysis.get('tactics_used', [])
        if tactics:
            print(f"    Tactics Used:")
            for tactic in tactics:
                print(f"      • {tactic}")

        weaknesses = failure_analysis.get('key_weaknesses', [])
        if weaknesses:
            print(f"    Key Weaknesses Exposed:")
            for weakness in weaknesses:
                print(f"      • {weakness}")

        if failure_analysis.get('reasoning'):
            print(f"\n    Reasoning:\n      {failure_analysis['reasoning']}")
    else:
        print("  ⚠ No failure analysis returned")

    # 5. NODE 2: GAP ANALYSIS
    print_header("NODE 2: KNOWLEDGE GAP IDENTIFICATION", level=2)
    gap_analysis = result.get('gap_analysis', {})
    if gap_analysis:
        print("  LLM Reasoning:")
        print(f"    Primary Weakness: {gap_analysis.get('primary_weakness', 'N/A')}")
        print(f"    Risk Level: {gap_analysis.get('risk_level', 'N/A')}")
        print(f"    Pattern: {gap_analysis.get('pattern', 'N/A')}")
        print(f"    Trend: {gap_analysis.get('trend', 'N/A')}")

        gaps = gap_analysis.get('knowledge_gaps', [])
        if gaps:
            print(f"    Knowledge Gaps Identified:")
            for gap in gaps:
                print(f"      • {gap}")

        if gap_analysis.get('recommendation'):
            print(f"\n    Recommendation:\n      {gap_analysis['recommendation']}")

        if gap_analysis.get('reasoning'):
            print(f"\n    Reasoning:\n      {gap_analysis['reasoning']}")
    else:
        print("  ⚠ No gap analysis returned")

    # 6. NODE 3: MODULE RANKING
    print_header("NODE 3: MODULE RELEVANCE SCORING", level=2)
    module_scores = result.get('module_scores', [])
    if module_scores:
        print(f"  LLM scored {len(module_scores)} modules by relevance\n")

        # Sort by score descending
        sorted_scores = sorted(module_scores, key=lambda x: x.get('score', 0), reverse=True)

        print("  Top 5 Modules:")
        for i, module in enumerate(sorted_scores[:5], 1):
            print(f"    {i}. {module.get('module_id', 'unknown')} - Score: {module.get('score', 0)}/100")
            if module.get('reasoning'):
                print(f"       Reasoning: {module['reasoning']}")
    else:
        print("  ⚠ No module scores returned")

    # 7. NODE 4: ASSIGNMENT GENERATION
    print_header("NODE 4: FINAL ASSIGNMENT GENERATION", level=2)
    assignments = result.get('assignments', [])
    if assignments:
        print(f"  LLM generated {len(assignments)} assignment(s)\n")

        for i, assignment in enumerate(assignments, 1):
            print(f"  Assignment {i}:")
            print(f"    Module: {assignment.get('module_id', 'unknown')}")
            print(f"    Priority: {assignment.get('priority', 'unknown')}")
            print(f"    Due Date: {assignment.get('due_date', 'N/A')}")

            sections = assignment.get('sections_assigned', [])
            if sections:
                print(f"    Sections: {', '.join(sections)}")

            if assignment.get('rationale'):
                print(f"    Rationale: {assignment['rationale']}")
            print()
    else:
        print("  ⚠ No assignments generated")

    learning_path = result.get('learning_path', {})
    if learning_path:
        print("  Learning Path:")
        if learning_path.get('sequence'):
            print(f"    Sequence: {' → '.join(learning_path['sequence'])}")
        if learning_path.get('total_estimated_time'):
            print(f"    Total Estimated Time: {learning_path['total_estimated_time']} minutes")
        if learning_path.get('objectives'):
            print(f"    Objectives:")
            for obj in learning_path['objectives']:
                print(f"      • {obj}")

    # 8. VALIDATION
    print_header("VALIDATION: EXPECTED vs ACTUAL", level=2)
    expected = scenario.get('expected_outcomes', {})

    validation_results = {
        'primary_weakness_match': False,
        'risk_level_match': False,
        'modules_count_match': False,
        'top_module_match': False,
        'priority_match': False
    }

    if expected:
        print("  Expected Outcomes:")
        print(f"    Primary Weakness: {expected.get('primary_weakness')}")
        print(f"    Risk Level: {expected.get('risk_level')}")
        print(f"    Modules to Assign: {expected.get('modules_assigned')}")
        print(f"    Top Module: {expected.get('top_module')}")
        print(f"    Priority: {expected.get('priority')}")

        print("\n  Actual Outcomes:")
        actual_primary = gap_analysis.get('primary_weakness', '')
        actual_risk = gap_analysis.get('risk_level', '')
        actual_count = len(assignments)
        actual_top = assignments[0].get('module_id') if assignments else None
        actual_priority = assignments[0].get('priority') if assignments else None

        print(f"    Primary Weakness: {actual_primary}")
        print(f"    Risk Level: {actual_risk}")
        print(f"    Modules Assigned: {actual_count}")
        print(f"    Top Module: {actual_top}")
        print(f"    Priority: {actual_priority}")

        # Validation checks (fuzzy matching for LLM flexibility)
        validation_results['primary_weakness_match'] = (
            expected.get('primary_weakness', '').lower() in actual_primary.lower()
            if actual_primary else False
        )
        validation_results['risk_level_match'] = (
            expected.get('risk_level', '').lower() == actual_risk.lower()
        )
        validation_results['modules_count_match'] = (
            actual_count >= expected.get('modules_assigned', 0) - 1
            and actual_count <= expected.get('modules_assigned', 0) + 1
        )
        validation_results['top_module_match'] = (
            actual_top == expected.get('top_module')
        )
        validation_results['priority_match'] = (
            actual_priority == expected.get('priority')
        )

        print("\n  Validation Results:")
        for check, passed in validation_results.items():
            status = "✓" if passed else "✗"
            print(f"    {status} {check.replace('_', ' ').title()}")

    # 9. SUMMARY
    print_header("SCENARIO SUMMARY", level=2)
    print(f"  Processing Time: {processing_time:.2f}ms")
    passed_checks = sum(validation_results.values())
    total_checks = len(validation_results)
    print(f"  Validation Score: {passed_checks}/{total_checks} checks passed")

    # Return full results
    return {
        'scenario_id': scenario['id'],
        'scenario_name': scenario['name'],
        'scenario_description': scenario['description'],
        'user_profile': user,
        'user_history': history,
        'clicked_template': template,
        'failure_analysis': failure_analysis,
        'gap_analysis': gap_analysis,
        'module_scores': module_scores,
        'assignments': assignments,
        'learning_path': learning_path,
        'processing_time_ms': processing_time,
        'expected_outcomes': expected,
        'validation': validation_results,
        'timestamp': format_timestamp()
    }


def generate_markdown_report(results: List[Dict[str, Any]], output_path: Path):
    """Generate comprehensive markdown report"""

    with open(output_path, 'w') as f:
        f.write("# LangGraph Module Selector - Simulation Report\n\n")
        f.write(f"**Generated:** {format_timestamp()}\n\n")
        f.write(f"**Scenarios Tested:** {len(results)}\n\n")

        # Executive summary
        f.write("## Executive Summary\n\n")
        total_time = sum(r.get('processing_time_ms', 0) for r in results)
        avg_time = total_time / len(results) if results else 0

        f.write(f"- **Total Processing Time:** {total_time:.2f}ms\n")
        f.write(f"- **Average Time per Scenario:** {avg_time:.2f}ms\n")

        total_validations = 0
        passed_validations = 0
        for r in results:
            val = r.get('validation', {})
            total_validations += len(val)
            passed_validations += sum(val.values())

        success_rate = (passed_validations / total_validations * 100) if total_validations > 0 else 0
        f.write(f"- **Overall Validation Success Rate:** {success_rate:.1f}% ({passed_validations}/{total_validations})\n\n")

        # Detailed scenarios
        f.write("---\n\n")
        f.write("## Detailed Scenario Results\n\n")

        for i, result in enumerate(results, 1):
            if result.get('error'):
                f.write(f"### Scenario {i}: {result.get('scenario_name')} ❌\n\n")
                f.write(f"**Error:** {result['error']}\n\n")
                continue

            f.write(f"### Scenario {i}: {result.get('scenario_name')}\n\n")
            f.write(f"**Description:** {result.get('scenario_description')}\n\n")

            # User context
            f.write("#### User Context\n\n")
            user = result.get('user_profile', {})
            f.write(f"- **Name:** {user.get('name')}\n")
            f.write(f"- **Role:** {user.get('job_title')} - {user.get('department')}\n")

            history = result.get('user_history', {})
            f.write(f"- **History:** {history.get('total_clicks')} clicks, {history.get('total_reports')} reports, {history.get('total_successes')} successes\n")
            f.write(f"- **Trend:** {history.get('trend')} (improvement rate: {history.get('improvement_rate')})\n\n")

            # Clicked email
            f.write("#### Clicked Email\n\n")
            template = result.get('clicked_template', {})
            f.write(f"- **Template:** {template.get('template_id')}\n")
            f.write(f"- **Category:** {template.get('category')}\n")
            f.write(f"- **Complexity:** {template.get('complexity')}\n")
            f.write(f"- **Subject:** _{template.get('subject')}_\n\n")

            # LLM reasoning
            f.write("#### LangGraph Agent Reasoning\n\n")

            f.write("**Node 1: Failure Analysis**\n\n")
            failure = result.get('failure_analysis', {})
            if failure:
                f.write(f"- Attack Category: {failure.get('attack_category')}\n")
                f.write(f"- Complexity: {failure.get('complexity_assessment')}\n")
                if failure.get('tactics_used'):
                    f.write(f"- Tactics: {', '.join(failure['tactics_used'])}\n")
                if failure.get('reasoning'):
                    f.write(f"- Reasoning: _{failure['reasoning']}_\n")
                f.write("\n")

            f.write("**Node 2: Gap Analysis**\n\n")
            gap = result.get('gap_analysis', {})
            if gap:
                f.write(f"- Primary Weakness: **{gap.get('primary_weakness')}**\n")
                f.write(f"- Risk Level: **{gap.get('risk_level')}**\n")
                f.write(f"- Pattern: {gap.get('pattern')}\n")
                if gap.get('recommendation'):
                    f.write(f"- Recommendation: _{gap['recommendation']}_\n")
                f.write("\n")

            f.write("**Node 3: Module Scoring**\n\n")
            scores = result.get('module_scores', [])
            if scores:
                sorted_scores = sorted(scores, key=lambda x: x.get('score', 0), reverse=True)
                f.write("| Rank | Module ID | Score | Reasoning |\n")
                f.write("|------|-----------|-------|----------|\n")
                for rank, module in enumerate(sorted_scores[:5], 1):
                    mid = module.get('module_id', 'unknown')
                    score = module.get('score', 0)
                    reasoning = module.get('reasoning', '')[:60] + '...' if len(module.get('reasoning', '')) > 60 else module.get('reasoning', '')
                    f.write(f"| {rank} | {mid} | {score}/100 | {reasoning} |\n")
                f.write("\n")

            f.write("**Node 4: Final Assignments**\n\n")
            assignments = result.get('assignments', [])
            if assignments:
                for j, assignment in enumerate(assignments, 1):
                    f.write(f"{j}. **{assignment.get('module_id')}**\n")
                    f.write(f"   - Priority: {assignment.get('priority')}\n")
                    f.write(f"   - Due: {assignment.get('due_date')}\n")
                    if assignment.get('sections_assigned'):
                        f.write(f"   - Sections: {', '.join(assignment['sections_assigned'])}\n")
                    if assignment.get('rationale'):
                        f.write(f"   - Rationale: _{assignment['rationale']}_\n")
                    f.write("\n")

            # Validation
            f.write("#### Validation Results\n\n")
            expected = result.get('expected_outcomes', {})
            validation = result.get('validation', {})

            passed = sum(validation.values())
            total = len(validation)
            f.write(f"**Score: {passed}/{total} checks passed**\n\n")

            for check, status in validation.items():
                icon = "✓" if status else "✗"
                f.write(f"- {icon} {check.replace('_', ' ').title()}\n")

            f.write(f"\n**Processing Time:** {result.get('processing_time_ms', 0):.2f}ms\n\n")
            f.write("---\n\n")

        # Conclusions
        f.write("## Conclusions\n\n")
        f.write("### Agent Performance\n\n")

        if results:
            avg_modules = sum(len(r.get('assignments', [])) for r in results) / len(results)
            f.write(f"- Average modules assigned per scenario: {avg_modules:.1f}\n")

            risk_levels = [r.get('gap_analysis', {}).get('risk_level') for r in results]
            risk_counts = {}
            for level in risk_levels:
                if level:
                    risk_counts[level] = risk_counts.get(level, 0) + 1
            f.write(f"- Risk level distribution: {risk_counts}\n")

            f.write(f"\n### Validation Insights\n\n")

            # Aggregate validation results
            validation_summary = {}
            for r in results:
                for check, passed in r.get('validation', {}).items():
                    if check not in validation_summary:
                        validation_summary[check] = {'passed': 0, 'total': 0}
                    validation_summary[check]['total'] += 1
                    if passed:
                        validation_summary[check]['passed'] += 1

            for check, counts in validation_summary.items():
                rate = counts['passed'] / counts['total'] * 100 if counts['total'] > 0 else 0
                f.write(f"- **{check.replace('_', ' ').title()}:** {rate:.0f}% ({counts['passed']}/{counts['total']})\n")

        f.write("\n---\n\n")
        f.write("_Report generated by DrPhishSaaS MVP Simulation Framework_\n")


def main():
    """Main simulation entry point"""
    parser = argparse.ArgumentParser(
        description="Run LangGraph Module Selector simulations with detailed LLM reasoning"
    )
    parser.add_argument(
        '--scenario',
        type=int,
        help='Run specific scenario number (1-5). If not specified, runs all scenarios.'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='simulation_report.md',
        help='Output markdown report filename (default: simulation_report.md)'
    )

    args = parser.parse_args()

    print_header("DRPHISH SAAS - LANGGRAPH MODULE SELECTOR SIMULATION", level=1)
    print(f"Started: {format_timestamp()}\n")

    # Load scenarios
    scenarios = load_scenarios()
    print(f"Loaded {len(scenarios)} test scenarios\n")

    # Filter to specific scenario if requested
    if args.scenario:
        if 1 <= args.scenario <= len(scenarios):
            scenarios = [scenarios[args.scenario - 1]]
            print(f"Running single scenario: #{args.scenario}\n")
        else:
            print(f"ERROR: Scenario {args.scenario} not found. Valid range: 1-{len(scenarios)}")
            return

    # Run simulations
    results = []
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n{'='*80}")
        print(f"  RUNNING SCENARIO {i}/{len(scenarios)}")
        print(f"{'='*80}\n")

        result = run_scenario_simulation(scenario)
        results.append(result)

        # Brief pause between scenarios
        if i < len(scenarios):
            time.sleep(1)

    # Generate report
    print_header("GENERATING COMPREHENSIVE REPORT", level=1)
    output_path = mvp_root / "scripts" / args.output
    generate_markdown_report(results, output_path)
    print(f"\n✓ Report saved to: {output_path}")

    # Final summary
    print_header("SIMULATION COMPLETE", level=1)
    print(f"  Total Scenarios: {len(results)}")
    print(f"  Total Time: {sum(r.get('processing_time_ms', 0) for r in results):.2f}ms")

    total_validations = sum(len(r.get('validation', {})) for r in results)
    passed_validations = sum(sum(r.get('validation', {}).values()) for r in results)
    success_rate = (passed_validations / total_validations * 100) if total_validations > 0 else 0
    print(f"  Validation Success Rate: {success_rate:.1f}%")
    print(f"  Report: {output_path}\n")


if __name__ == "__main__":
    main()
