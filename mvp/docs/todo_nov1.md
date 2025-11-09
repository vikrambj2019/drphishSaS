# TODO - November 1, 2025
## Learning Module Enhancement - LLM-Powered Assignment System

**Goal:** Transform basic assignment system into intelligent, LLM-powered educational pathway using LangGraph agents.

---

## Phase 1: Content Creation (8-10 Learning Modules)
**Estimated Time:** 6-8 hours

- [ ] **Module 1:** `url-inspection.md` - URL Inspection & Link Safety (Beginner, 10min)
  - Sections: spotting-domains, hovering-links, url-shorteners, typosquatting

- [ ] **Module 2:** `email-auth-basics.md` - Email Authentication Basics (Beginner, 12min)
  - Sections: spf-dkim-dmarc, sender-verification, reply-to-tricks

- [ ] **Module 3:** `credential-protection.md` - Credential Harvesting Defense (Beginner, 15min)
  - Sections: recognizing-fake-logins, password-managers, mfa-basics

- [ ] **Module 4:** `pressure-tactics.md` - Recognizing Urgency & Pressure (Intermediate, 12min)
  - Sections: urgency-manipulation, deadline-tricks, fear-tactics, scarcity-tricks

- [ ] **Module 5:** `bec-awareness.md` - Business Email Compromise (Intermediate, 18min)
  - Sections: ceo-impersonation, authority-verification, wire-fraud, out-of-band-confirmation

- [ ] **Module 6:** `social-engineering.md` - Social Engineering Tactics (Intermediate, 15min)
  - Sections: manipulation-tactics, pretexting, trust-exploitation, emotional-triggers

- [ ] **Module 7:** `email-analysis.md` - Deep Email Analysis (Advanced, 20min)
  - Sections: header-inspection, reply-to-vs-from, forwarding-chains, email-threading

- [ ] **Module 8:** `domain-spoofing.md` - Advanced Domain Spoofing (Advanced, 15min)
  - Sections: homograph-attacks, idn-attacks, subdomain-tricks, punycode

- [ ] **Module 9:** `safe-attachments.md` - Attachment Safety & Malware (Intermediate, 12min)
  - Sections: dangerous-file-types, macro-documents, sandboxing, attachment-verification

- [ ] **Module 10:** `reporting-procedures.md` - When & How to Report (Beginner, 8min)
  - Sections: red-flag-checklist, reporting-process, incident-response

**Deliverable:** 10 comprehensive markdown files in `mvp/modules/`

---

## Phase 2: LangGraph Agent Architecture
**Estimated Time:** 8-10 hours

### 2.1 Project Structure Setup
- [ ] Create `mvp/langgraph_agents/` directory
- [ ] Create `mvp/langgraph_agents/module_selector/` subdirectory
- [ ] Create `__init__.py` files

### 2.2 State & Schema Design
- [ ] Create `mvp/langgraph_agents/module_selector/state.py`
  - Define `ModuleSelectorState` TypedDict
  - Input fields: user_id, user_profile, clicked_email, user_history, available_modules
  - Intermediate fields: failure_analysis, gap_analysis, module_scores
  - Output fields: assignments, learning_path, gap_analysis

### 2.3 Prompt Engineering
- [ ] Create `mvp/langgraph_agents/module_selector/prompts.py`
  - `failure_analysis_prompt()`: Extract tactics from clicked email
  - `gap_analysis_prompt()`: Identify knowledge gaps from history
  - `module_ranking_prompt()`: Score modules by relevance
  - `assignment_generation_prompt()`: Create final assignments with rationale

### 2.4 Agent Nodes
- [ ] Create `mvp/langgraph_agents/module_selector/nodes.py`
  - `analyze_failure_pattern(state)`: Node 1 - Analyze attack tactics
  - `identify_knowledge_gaps(state)`: Node 2 - Find learning gaps
  - `rank_modules(state)`: Node 3 - Score and rank modules
  - `generate_assignments(state)`: Node 4 - Create assignment structure

### 2.5 Helper Tools
- [ ] Create `mvp/langgraph_agents/module_selector/tools.py`
  - `load_all_modules()`: Load module metadata from filesystem
  - `build_user_history()`: Compile user click/assignment history
  - `load_template_details()`: Get clicked template metadata
  - `calculate_risk_level()`: Assess user risk based on role/history

### 2.6 Graph Definition
- [ ] Create `mvp/langgraph_agents/module_selector/graph.py`
  - Define LangGraph StateGraph
  - Add 4 nodes
  - Connect edges: analyze → identify → rank → generate
  - Compile and export graph

**Deliverable:** Complete LangGraph module selector agent

---

## Phase 3: Integration with Existing System
**Estimated Time:** 2-3 hours

### 3.1 Update Assignment Engine
- [ ] Update `mvp/engine/assignment.py`
  - Import LangGraph selector
  - Replace simple if/else with agent invocation
  - Build input state from user data
  - Persist assignments to JSON
  - Return structured response

### 3.2 Update Response Handler
- [ ] Update `mvp/engine/response.py`
  - Pass template_id to assign_learning()
  - Pass full template metadata
  - Update API response to include gap_analysis and learning_path

### 3.3 Update API Routes
- [ ] Update `mvp/api/routes.py`
  - Update AssignLearningRequest schema (add template_id)
  - Update response models for new fields
  - Add endpoint documentation

### 3.4 Data Structure Updates
- [ ] Extend `mvp/data/assignments.json` schema
  - Add priority, reason, estimated_time_minutes fields
  - Add gap_analysis and learning_path metadata
  - Add assignment status tracking

**Deliverable:** Integrated LLM-powered assignment system

---

## Phase 4: Testing Strategy & Simulation
**Estimated Time:** 4-6 hours (FOCUS AREA)

### 4.1 Test Data Creation
- [ ] Create `mvp/scripts/create_test_users.py`
  - Generate 20 diverse user profiles
  - Vary: job_title, department, risk_level, experience
  - Include: Finance, HR, IT, Sales, Executive, General Staff

- [ ] Create `mvp/scripts/seed_click_history.py`
  - Generate realistic click patterns for test users
  - Scenario 1: First-time clicker (no history)
  - Scenario 2: Repeat clicker (same category)
  - Scenario 3: Cross-category clicker (diverse failures)
  - Scenario 4: High performer (few clicks, many reports)
  - Scenario 5: Completed modules (with progress)

### 4.2 Simulation Framework
- [ ] Create `mvp/scripts/simulate_assignment.py`
  - Simulation runner for individual scenarios
  - Input: user_profile, click_event, history
  - Output: Detailed simulation report with LLM reasoning
  - Format:
    ```
    ========================================
    SIMULATION: First-Time Finance Manager
    ========================================

    USER PROFILE:
    - Name: Alex Chen
    - Role: Finance Manager
    - Department: Finance
    - Risk Level: High

    CLICKED EMAIL:
    - Template: CEO_WIRE_F002
    - Subject: "Urgent: Wire Transfer Needed"
    - Category: CEO Fraud / BEC
    - Complexity: Hard
    - Tactics: [urgency, authority, financial]

    USER HISTORY:
    - Total Sent: 1
    - Total Clicks: 1 (this one)
    - Total Reports: 0
    - Previous Modules: None

    ----------------------------------------
    LLM AGENT REASONING:
    ----------------------------------------

    [Node 1] Failure Analysis:
    {LLM output explaining what tactics were used}

    [Node 2] Gap Analysis:
    {LLM output identifying knowledge gaps}

    [Node 3] Module Ranking:
    {LLM output with scored modules}

    [Node 4] Assignment Generation:
    {LLM output with final assignments}

    ----------------------------------------
    FINAL ASSIGNMENTS:
    ----------------------------------------

    1. [CRITICAL] bec-awareness (18min)
       Sections: authority-verification, wire-fraud, ceo-impersonation
       Reason: First BEC click in high-risk finance role. Critical gap.

    2. [HIGH] pressure-tactics (12min)
       Sections: urgency-manipulation, deadline-tricks
       Reason: Email used urgent language. Need pressure recognition.

    ----------------------------------------
    LEARNING PATH:
    ----------------------------------------
    Current Stage: Beginner
    Next Milestone: Complete 2 modules
    Progress: 0%

    ========================================
    ```

- [ ] Create `mvp/scripts/test_all_scenarios.py`
  - Run all 5 test scenarios
  - Generate comprehensive simulation report
  - Compare LLM outputs for consistency
  - Validate assignments match expected patterns

### 4.3 Test Scenarios (Detailed)

- [ ] **Scenario 1: First-Time Clicker (Finance)**
  - User: Finance Manager, never clicked before
  - Clicks: CEO wire transfer (BEC, Hard)
  - Expected Modules: bec-awareness (critical), pressure-tactics (high)
  - Expected Gap: Authority verification, urgency recognition
  - Test: Verify appropriate beginner/intermediate modules assigned

- [ ] **Scenario 2: Repeat Clicker (Same Category)**
  - User: HR Coordinator, clicked 3 times
  - Clicks: All credential harvesting (fake logins)
  - Previous Modules: url-inspection (not completed)
  - Expected Modules: credential-protection (critical), email-analysis (medium)
  - Expected Gap: Persistent credential weakness, needs intervention
  - Test: Verify escalation and pattern recognition

- [ ] **Scenario 3: Cross-Category Clicker**
  - User: IT Engineer, clicked 4 different types
  - Clicks: BEC, credential harvest, malware, domain spoof
  - Expected Modules: email-auth-basics (foundation), social-engineering (patterns)
  - Expected Gap: Fundamental email security knowledge
  - Test: Verify foundational modules prioritized

- [ ] **Scenario 4: High Performer**
  - User: Security-aware exec, 10 reports, 1 click
  - Clicks: Advanced homograph attack (Very Hard)
  - Previous Modules: Completed 3 beginner modules
  - Expected Modules: domain-spoofing (advanced only)
  - Expected Gap: Advanced tactics only
  - Test: Verify no beginner modules assigned

- [ ] **Scenario 5: Completed Modules with Progress**
  - User: Sales rep, clicked twice
  - Completed Modules: url-inspection, credential-protection
  - Clicks: Social engineering email (pretexting)
  - Expected Modules: social-engineering (next in progression)
  - Expected Gap: Continue intermediate progression
  - Test: Verify no duplicate assignments, progression logic

### 4.4 Validation & Metrics
- [ ] Create `mvp/scripts/validate_assignments.py`
  - Check assignment quality metrics
  - Validate no duplicate modules for completed work
  - Verify difficulty progression is appropriate
  - Check LLM reasoning is coherent
  - Measure response time (<3 seconds)
  - Estimate LLM costs per assignment

- [ ] Create assignment quality report
  - Module-to-category match rate (target >90%)
  - Duplicate assignment rate (target 0%)
  - Difficulty progression appropriateness
  - Average modules assigned per click
  - User satisfaction scoring (future)

### 4.5 Integration Testing
- [ ] Test with `test_flow.py`
  - Run end-to-end flow with new assignment system
  - Verify API responses include gap_analysis
  - Verify assignments are persisted correctly
  - Test with real OpenAI API (monitor costs)

- [ ] Create `mvp/scripts/test_module_assignment_e2e.py`
  - Full end-to-end automated test
  - Mock user clicks different templates
  - Verify assignments update correctly
  - Check telemetry tracking
  - Validate JSON data integrity

**Deliverable:** Comprehensive simulation framework with detailed reports

---

## Phase 5: Documentation & Polish
**Estimated Time:** 2 hours

- [ ] Update `CLAUDE.md`
  - Document LangGraph architecture
  - Add Module Selector Agent details
  - Update API schemas
  - Add testing instructions

- [ ] Update `AGENTS.md`
  - Add detailed agent flow diagrams
  - Document state transitions
  - Add prompt examples
  - Include simulation examples

- [ ] Create `mvp/langgraph_agents/README.md`
  - Agent architecture overview
  - How to extend with new agents
  - Testing guidelines
  - Performance considerations

- [ ] Add inline documentation
  - Docstrings for all functions
  - Type hints throughout
  - Example usage in comments

**Deliverable:** Complete documentation

---

## Dependencies to Install

```bash
pip install langgraph langchain-core langchain-openai
```

---

## Success Criteria

- ✅ 10 comprehensive learning modules created
- ✅ LangGraph Module Selector Agent working
- ✅ Integrated with existing assignment flow
- ✅ All 5 test scenarios pass with appropriate assignments
- ✅ Simulation reports show coherent LLM reasoning
- ✅ Assignment generation <3 seconds
- ✅ No duplicate assignments for completed modules
- ✅ Module-to-category match rate >90%
- ✅ LLM costs <$0.02 per assignment
- ✅ Full documentation complete

---

## Timeline

| Phase | Hours | Target Completion |
|-------|-------|-------------------|
| Phase 1 (Modules) | 6-8h | Day 1-2 |
| Phase 2 (LangGraph) | 8-10h | Day 2-3 |
| Phase 3 (Integration) | 2-3h | Day 3 |
| Phase 4 (Testing) | 4-6h | Day 4 |
| Phase 5 (Docs) | 2h | Day 4 |
| **TOTAL** | **22-29h** | **4 days** |

---

## Notes

- Focus heavily on Phase 4 (Testing/Simulation) per user request
- Each simulation should show detailed LLM reasoning at each node
- Create reusable simulation framework for future testing
- Track LLM costs carefully during testing
- Consider adding visualization of agent decision tree later

---

**Status:** Ready to begin
**Started:** November 1, 2025
**Current Phase:** Phase 1 - Content Creation
