# LangGraph Module Selector Agent - Implementation Summary

**Date:** November 1, 2025
**Status:** Phase 2 Complete ✅

---

## What We Built

### Phase 1: Learning Modules ✅
- Created 10 comprehensive learning module stubs with proper YAML frontmatter
- 2 complete modules with full content (~1,140 lines):
  - `url-inspection.md` (487 lines)
  - `email-auth-basics.md` (653 lines)
- 8 stub modules ready for content:
  - credential-protection, pressure-tactics, bec-awareness
  - social-engineering, email-analysis, domain-spoofing
  - safe-attachments, reporting-procedures

### Phase 2: LangGraph Agent ✅

#### Architecture Components

**1. State Schema (`state.py`)**
- Comprehensive TypedDict defining agent state
- Inputs: user_id, user_profile, clicked_email, user_history, available_modules
- Intermediate: failure_analysis, gap_analysis, module_scores
- Outputs: assignments, learning_path
- Metadata: agent_version, processing_time_ms, error

**2. Prompt Engineering (`prompts.py`)**
- 4 sophisticated LLM prompts for each agent node:
  - `failure_analysis_prompt`: Extract attack tactics and user weaknesses
  - `gap_analysis_prompt`: Identify systemic knowledge gaps with pattern recognition
  - `module_ranking_prompt`: Score modules 0-100 with detailed criteria
  - `assignment_generation_prompt`: Create prioritized assignments with rationale

**3. Helper Tools (`tools.py`)**
- `load_all_modules()`: Parse module metadata from filesystem
- `build_user_history()`: Compile comprehensive user learning history
- `load_template_details()`: Get clicked template metadata
- `calculate_due_date()`: Priority-based due dates (7-30 days)
- YAML frontmatter parser (simple implementation)

**4. Agent Nodes (`nodes.py`)**
- **Node 1: `analyze_failure_pattern`**
  - Calls LLM with failure_analysis_prompt
  - Identifies attack category, tactics used, complexity
  - Extracts key weaknesses user missed
  - Graceful JSON parsing with fallbacks

- **Node 2: `identify_knowledge_gaps`**
  - Calls LLM with gap_analysis_prompt
  - Analyzes user history for patterns
  - Assesses risk level and trend (improving/declining)
  - Provides recommendations (training vs. escalation)

- **Node 3: `rank_modules`**
  - Calls LLM with module_ranking_prompt
  - Scores each module 0-100 on relevance
  - Considers: direct weakness match, tactics coverage, difficulty, prerequisites, novelty
  - Returns sorted list of scored modules

- **Node 4: `generate_assignments`**
  - Calls LLM with assignment_generation_prompt
  - Selects 1-3 top modules
  - Sets priority (critical/high/medium/low)
  - Generates rationale and learning path
  - Calculates due dates

**5. Graph Definition (`graph.py`)**
- LangGraph StateGraph connecting 4 nodes
- Linear flow: analyze → identify → rank → generate → END
- `invoke_module_selector()`: High-level invocation function
- Error handling and fallbacks throughout
- Processing time tracking

#### Integration

**Updated Files:**

**1. `mvp/engine/assignment.py`**
- Replaced simple if/else with LangGraph agent invocation
- Loads user data, template details, module catalog
- Calls `invoke_module_selector()` from LangGraph
- Persists assignments to JSON
- Fallback to original logic if LangGraph unavailable
- Returns: assignments, gap_analysis, learning_path

**2. `mvp/api/routes.py`**
- Added `template_id` to `AssignLearningRequest`
- Updated `/api/assign-learning` to pass template_id
- Enhanced endpoint documentation

**3. `mvp/scripts/test_flow.py`**
- Passes `template_id` to assign-learning endpoint
- Displays Gap Analysis with LLM reasoning
- Displays Learning Path with progress metrics
- Shows all agent intelligence to user

---

## Agent Decision Flow

```
User Clicks Phishing Email
         │
         ▼
┌─────────────────────────────┐
│  POST /api/event (clicked)  │
│  Returns: action="assign_learning", failure_tags │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────────────────┐
│  POST /api/assign-learning              │
│  Params: user_id, template_id, tags     │
└──────────┬──────────────────────────────┘
           │
           ▼
┌─────────────────────────────────────────┐
│  assignment.py calls LangGraph Agent    │
└──────────┬──────────────────────────────┘
           │
           ▼
    ┌──────────────────┐
    │  LangGraph Agent │
    └──────────────────┘
            │
            ├─► Node 1: Analyze Failure
            │     Input: clicked_email, user_profile
            │     Output: failure_analysis
            │       {attack_category, tactics_used, key_weaknesses, reasoning}
            │
            ├─► Node 2: Identify Gaps
            │     Input: failure_analysis, user_history
            │     Output: gap_analysis
            │       {primary_weakness, risk_level, trend, recommendation, reasoning}
            │
            ├─► Node 3: Rank Modules
            │     Input: failure_analysis, gap_analysis, available_modules
            │     Output: module_scores (sorted 0-100)
            │       [{module_id, relevance_score, matches_weakness, reasoning}, ...]
            │
            └─► Node 4: Generate Assignments
                  Input: gap_analysis, module_scores
                  Output: assignments, learning_path
                    assignments: [{module_id, priority, sections, reason, due_date}, ...]
                    learning_path: {current_stage, next_milestone, progress_percentage}

         │
         ▼
┌─────────────────────────────┐
│  Response to User           │
│  - Assignments (1-3 modules)│
│  - Gap Analysis             │
│  - Learning Path            │
│  - Processing Time          │
└─────────────────────────────┘
```

---

## Example LLM Reasoning Chain

**User:** Finance Manager clicks CEO wire transfer email (BEC, Hard complexity)

### Node 1 Output (Failure Analysis):
```json
{
  "attack_category": "Business Email Compromise (BEC)",
  "tactics_used": ["urgency", "authority", "financial_manipulation", "executive_impersonation"],
  "complexity_level": "Hard",
  "target_role": "Finance/Accounting",
  "key_weaknesses": [
    "Failed to verify authority through out-of-band channel",
    "Succumbed to urgency pressure despite high-risk transaction",
    "Didn't question unusual wire transfer request"
  ],
  "reasoning": "This is a sophisticated BEC attack using CEO impersonation with urgent wire transfer request. User is in high-risk finance role and should have followed verification procedures for large financial transactions."
}
```

### Node 2 Output (Gap Analysis):
```json
{
  "primary_weakness": "Authority verification and out-of-band confirmation procedures",
  "secondary_weakness": "Resistance to urgency manipulation",
  "pattern": "First BEC click for this user, but in high-risk role (Finance)",
  "risk_level": "critical",
  "trend": "stable (first click)",
  "recommendation": "IMMEDIATE: Assign BEC awareness module. ESCALATE: Notify manager due to high-risk role + BEC failure.",
  "reasoning": "Finance Manager clicking BEC email is CRITICAL risk. One click can result in $50K+ loss. User lacks BEC-specific training. Immediate intervention required with manager notification."
}
```

### Node 3 Output (Module Scores):
```json
[
  {
    "module_id": "bec-awareness",
    "module_title": "Business Email Compromise (BEC) Awareness",
    "relevance_score": 95,
    "matches_weakness": true,
    "prerequisite_met": true,
    "already_completed": false,
    "reasoning": "Perfect match - addresses primary weakness (BEC/authority verification), matches attack category exactly, appropriate for intermediate level"
  },
  {
    "module_id": "pressure-tactics",
    "module_title": "Recognizing Urgency & Pressure Tactics",
    "relevance_score": 75,
    "matches_weakness": true,
    "prerequisite_met": true,
    "already_completed": false,
    "reasoning": "Addresses secondary weakness (urgency manipulation), supports BEC module, helps recognize pressure tactics"
  },
  {
    "module_id": "email-auth-basics",
    "module_title": "Email Authentication Basics",
    "relevance_score": 40,
    "matches_weakness": false,
    "prerequisite_met": true,
    "already_completed": false,
    "reasoning": "General foundational knowledge, but user needs specific BEC training more urgently"
  }
]
```

### Node 4 Output (Final Assignments):
```json
{
  "assignments": [
    {
      "module_id": "bec-awareness",
      "priority": "critical",
      "sections": ["all"],
      "reason": "CRITICAL: Finance role + BEC click = high fraud risk. Must complete ALL sections on CEO fraud, authority verification, and wire transfer procedures immediately.",
      "estimated_time_minutes": 18,
      "due_date": "2025-11-08",
      "user_id": "u_001",
      "assigned_at": "2025-11-01T10:30:00Z",
      "status": "pending"
    },
    {
      "module_id": "pressure-tactics",
      "priority": "high",
      "sections": ["urgency-manipulation", "deadline-tricks"],
      "reason": "Email used urgent language to pressure immediate action. Learn to recognize and resist urgency manipulation in financial contexts.",
      "estimated_time_minutes": 8,
      "due_date": "2025-11-15",
      "user_id": "u_001",
      "assigned_at": "2025-11-01T10:30:00Z",
      "status": "pending"
    }
  ],
  "learning_path": {
    "current_stage": "intermediate",
    "next_milestone": "Complete BEC module + pressure tactics, then advance to email analysis",
    "total_modules_needed": 2,
    "progress_percentage": 0,
    "estimated_completion_days": 14
  }
}
```

---

## Next Steps (Phase 3 & 4)

### Install Dependencies
```bash
pip install langgraph langchain-core langchain-openai
```

### Test the Agent
```bash
# Start API server
python -m mvp.api.main

# Run test flow (in another terminal)
python -m mvp.scripts.test_flow
```

### Build Simulation Framework (YOUR FAVORITE PART!)
Create test scenarios that show detailed LLM reasoning at each step:

**Scenarios to implement:**
1. First-time Finance Manager clicks BEC email
2. Repeat clicker (3 credential harvesting emails)
3. Cross-category clicker (4 different attack types)
4. High performer (1 advanced click after 10 reports)
5. User with completed modules

**Each simulation shows:**
- User profile
- Clicked email details
- Node 1: Failure Analysis (LLM reasoning)
- Node 2: Gap Analysis (LLM reasoning)
- Node 3: Module Ranking (scores + reasoning)
- Node 4: Final Assignments (with rationale)
- Processing time

---

## File Structure

```
DrPhishSaaS/
├── mvp/
│   ├── langgraph_agents/          # NEW!
│   │   ├── __init__.py
│   │   └── module_selector/
│   │       ├── __init__.py
│   │       ├── state.py            # State schema
│   │       ├── prompts.py          # 4 LLM prompts
│   │       ├── tools.py            # Helper functions
│   │       ├── nodes.py            # 4 agent nodes
│   │       └── graph.py            # LangGraph definition
│   │
│   ├── modules/                    # Learning modules
│   │   ├── url-inspection.md       # COMPLETE (487 lines)
│   │   ├── email-auth-basics.md    # COMPLETE (653 lines)
│   │   ├── credential-protection.md  # Stub
│   │   ├── pressure-tactics.md       # Stub
│   │   ├── bec-awareness.md          # Stub
│   │   ├── social-engineering.md     # Stub
│   │   ├── email-analysis.md         # Stub
│   │   ├── domain-spoofing.md        # Stub
│   │   ├── safe-attachments.md       # Stub
│   │   └── reporting-procedures.md   # Stub
│   │
│   ├── engine/
│   │   ├── assignment.py          # UPDATED - LangGraph integration
│   │   └── ...
│   │
│   ├── api/
│   │   ├── routes.py              # UPDATED - template_id param
│   │   └── ...
│   │
│   └── scripts/
│       ├── test_flow.py           # UPDATED - shows LangGraph output
│       └── ...
│
├── todo_nov1.md                   # Project plan
└── LANGGRAPH_IMPLEMENTATION.md    # This file
```

---

## Success Metrics

When fully tested, we should see:

✅ **Agent Intelligence:**
- Relevant modules assigned >90% of time
- No duplicate assignments for completed modules
- Difficulty progression appropriate for user level
- Specific, actionable rationale for each assignment

✅ **User Outcomes:**
- Click rate decreases after module completion
- Users report phishing more often
- Time-to-report decreases

✅ **System Performance:**
- Assignment generation <3 seconds
- LLM costs <$0.02 per assignment
- No errors in production

---

## Implementation Stats

- **Files Created:** 8 new files
- **Files Modified:** 3 files
- **Total Lines of Code:** ~2,500 lines
- **LLM Prompts:** 4 sophisticated prompts
- **Agent Nodes:** 4 intelligent nodes
- **Estimated Time:** 4-5 hours of focused work
- **Status:** Phase 2 COMPLETE ✅

**Ready for testing and simulation!** 🚀
