# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**DrPhishSaaS** is an AI-powered phishing simulation and training platform with two parallel implementations:

- **MVP**: Lightweight LLM-centric phishing training agent (Python FastAPI + OpenAI)
- **Base**: Full-featured React/Vite frontend + FastAPI backend with Anthropic Claude integration

Both projects are defensive security tools designed for cybersecurity education and employee training.

## Key Commands

### MVP (Phishing Training Agent)

```bash
# Run the FastAPI backend
python -m mvp.api.main                    # Starts on port 8080 (configurable via PORT env var)

# Alternative with uvicorn directly
uvicorn mvp.api.main:app --reload --port 8080

# Seed initial data
python -m mvp.scripts.seed

# Test the full flow
python -m mvp.scripts.test_flow
```

### Base (Full Platform)

```bash
# Frontend (React/Vite)
cd Base && npm run dev                    # Dev server at http://localhost:5173
npm run build                             # Build to dist/
npm run preview                           # Preview built app
npm run lint                              # ESLint check

# Backend (FastAPI with Anthropic)
cd Base/python_backend
python main.py                            # Starts at http://localhost:8000

# Alternative with uvicorn
uvicorn main:app --reload                 # With auto-reload

# Demo script
python show_sample_emails.py              # Display sample phishing emails
```

## Architecture

### MVP Architecture (LLM-Centric Agent System)

**Directory Structure:**
- `mvp/templates/`: Departmental email template catalogs (emailtemplate-finance.md, emailtemplate-hr.md, emailtemplate-technology.md)
- `mvp/modules/`: 10 complete learning modules in Markdown with YAML frontmatter and section definitions
- `mvp/data/`: JSON-based storage (users.json, telemetry.json, assignments.json, events.jsonl)
- `mvp/engine/`: Core business logic modules
- `mvp/ai/`: OpenAI client (openai_client.py) and prompt templates (prompts.py)
- `mvp/api/`: FastAPI application (main.py, routes.py)
- `mvp/scripts/`: CLI utilities (seed.py, test_flow.py, simulate_assignment.py)
- `mvp/admin/`: Static HTML admin dashboard (served at /admin)
- `mvp/langgraph_agents/`: LangGraph-based intelligent decision agents
- `mvp/docs/`: Project documentation (testing guides, implementation details, planning docs)

**Core Engine Modules:**
- `selector.py`: Adaptive template selection with complexity targeting, heuristic scoring, and LLM re-ranking
- `response.py`: Event handling (delivered/opened/clicked/reported) with action decisions and educational feedback
- `assignment.py`: **LangGraph-powered intelligent module assignment** - 4-node pipeline with failure analysis, gap identification, module ranking, and assignment generation (with rule-based fallback)
- `scheduler.py`: Daily campaign scheduling with cooldown periods and send limits
- `chatbot.py`: RAG-based Q&A over learning modules (simple keyword scoring + LLM answer)
- `educational_feedback.py`: Point-of-click educational feedback generation for clicked emails
- `template_loader.py`: Parses departmental template catalog files (### Template markers + metadata)
- `store.py`: JSON/JSONL persistence layer with helper functions (load/save/append)
- `mailer.py`: Email delivery mock - writes outgoing emails to `mvp/data/outbox/<timestamp>_<user>.json` for review (not actual sending)

**LangGraph Module Selector Agent** (`mvp/langgraph_agents/module_selector/`):
- **4-Node Pipeline**: Failure Analysis → Gap Identification → Module Ranking → Assignment Generation
- **Intelligent Reasoning**: Contextual analysis based on user role, history, attack complexity, and previous training
- **Adaptive Assignment**: Different users receive personalized modules for the same phishing email
- **Transparent Output**: Returns detailed gap analysis, module scores, learning path, and rationale
- **Graceful Degradation**: Falls back to rule-based assignment if LangGraph unavailable
- **Files**: `state.py` (TypedDict state management), `prompts.py` (specialized LLM prompts), `nodes.py` (4 agent nodes), `graph.py` (orchestration), `tools.py` (data loading helpers)

**API Endpoints & Schemas:**

1. **POST /api/select-email**
   - Request: `{"user": {...}, "telemetry": {"previous_clicks": 0, "avg_read_seconds": 0.0, "last_template_ids": []}}`
   - Response: `{"template_id": "...", "subject": "...", "body_md": "...", "substitutions": {...}, "rationale": "..."}`

2. **POST /api/event**
   - Request: `{"user_id": "...", "template_id": "...", "event": "clicked|reported|opened|delivered", "metadata": {...}}`
   - Response: `{"action": "none|send_thanks|assign_learning", "message": "...", "failure_tags": [...], "educational_feedback": "...", "llm_context": {...}}`

3. **POST /api/educational-feedback**
   - Request: `{"user_id": "...", "template_id": "...", "subject": "...", "body": "..."}`
   - Response: `{"user_id": "...", "template_id": "...", "feedback_email": "...", "educational_type": "point_of_click", "llm_context": {...}}`

4. **POST /api/assign-learning** (LangGraph-powered)
   - Request: `{"user_id": "...", "failure_tags": ["link", "urgency"], "template_id": "ceo-wire"}`
   - Response: Enhanced with LangGraph reasoning:
     ```json
     {
       "user_id": "...",
       "assignments": [
         {
           "module_id": "bec-awareness",
           "priority": "critical",
           "due_date": "2025-11-08",
           "sections_assigned": ["ceo-impersonation", "authority-verification"],
           "rationale": "User fell for CEO fraud...",
           "status": "not_started"
         }
       ],
       "gap_analysis": {
         "primary_weakness": "Failure to verify sender authority",
         "risk_level": "critical",
         "pattern": "First-time failure on BEC attack",
         "knowledge_gaps": ["Email sender verification", "Authority confirmation"],
         "recommendation": "Immediate training on BEC awareness..."
       },
       "learning_path": {
         "sequence": ["bec-awareness", "email-auth-basics"],
         "total_estimated_time": 38,
         "objectives": ["Recognize CEO fraud", "Verify authority"]
       },
       "processing_time_ms": 3245.67
     }
     ```

5. **GET /api/schedule/daily**
   - Response: `{"candidates": [{"id": "...", "name": "...", ...}, ...]}`

6. **POST /api/chat**
   - Request: `{"question": "How do I spot phishing?"}`
   - Response: `{"answer": "..."}`

7. **GET /health**
   - Response: `{"status": "ok", "timestamp": "...", "model": "gpt-4o-mini"}`

**Content Format:**
- **Templates**: Structured markdown with `### Template [ID]: [Title]` headers, metadata fields (`- **Key**: Value`), Subject line, and Body in code fence. Placeholders use `[PLACEHOLDER]` syntax (e.g., `[FIRST_NAME]`, `[COMPANY_NAME]`).
- **Modules**: Markdown with YAML frontmatter containing id, title, tags, difficulty, estimated time, prerequisites, learning outcomes, and section definitions.

**Learning Modules** (10 complete modules, ~1,872 lines):
1. **url-inspection** (487 lines) - Foundational URL safety: domain spotting, hover inspection, shorteners, typosquatting
2. **email-auth-basics** (653 lines) - SPF/DKIM/DMARC authentication, sender verification, reply-to tricks
3. **credential-protection** - Fake login recognition, password managers, MFA, secure credentials
4. **pressure-tactics** - Urgency manipulation, deadline tricks, fear/scarcity tactics
5. **bec-awareness** - CEO fraud, authority verification, wire fraud, out-of-band confirmation
6. **social-engineering** - Manipulation tactics, pretexting, trust exploitation, emotional triggers
7. **email-analysis** - Header inspection, reply-to vs from, forwarding chains, threading
8. **domain-spoofing** - Homograph attacks, IDN abuse, subdomain tricks, punycode
9. **safe-attachments** - Dangerous file types, macro documents, sandboxing, verification
10. **reporting-procedures** - Red flag checklist, reporting process, incident response

Each module includes YAML metadata (id, title, difficulty, time estimate, prerequisites, learning outcomes) and detailed markdown content organized into sections with duration estimates.

### Base Architecture (Full Platform)

**Frontend (Base/src/):**
- React 18 + Vite build system
- Tailwind CSS + Lucide React icons
- Main component: `PhishGuardMVP.jsx` (comprehensive UI)
- Service layer: `src/services/ai/` (mirrors backend AI capabilities)
- Models: `src/models/` (data structures)

**Backend (Base/python_backend/):**
- FastAPI application with async lifecycle management
- Anthropic Claude API integration
- API versioning: `/api/v1/` prefix
- `api/endpoints.py`: AI service router
- `services/ai/`: AI capability implementations
- `templates/`: Email template storage
- CORS configured for `localhost:3000` and `localhost:5173`

**AI Capabilities** (documented in AI_CAPABILITIES.md):
1. Personalized Phishing Email Generation (5 complexity levels)
2. Dynamic Curriculum Assignment Engine
3. Adaptive Landing Page Generator
4. Risk Scoring & Prediction Engine
5. Campaign Intelligence & Optimization
6. Real-time Learning Analytics
7. Behavioral Pattern Recognition

## Environment Configuration

**Required .env location:** `/Users/vikrambandugula/Desktop/dexter/DrPhishSaaS/.env`

**MVP variables:**
```bash
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini              # Default model
LOG_LEVEL=INFO
PORT=8080                              # API server port
SEND_COOLDOWN_DAYS=7                   # Days between emails per user
DAILY_SEND_LIMIT=50                    # Max emails per day
```

**Base variables:**
```bash
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...                  # Optional fallback
GOOGLE_API_KEY=...                     # Optional
LOG_LEVEL=INFO
HOST=0.0.0.0
PORT=8000
DEBUG=False
```

See `mvp/.env.example` and `Base/python_backend/.env.example` for templates.

## Development Workflow

### MVP Development Pattern

1. **Content-managed approach**: Templates organized in departmental catalog files; modules as individual markdown files
2. **No database**: JSON file storage in `mvp/data/`
   - `users.json`: User profiles with job_title, department, company info
   - `telemetry.json`: User behavior tracking (clicks, reports, successes, last templates)
   - `assignments.json`: Learning module assignments
   - `events.jsonl`: Append-only event audit trail
3. **LLM-first decision making**: All major decisions (selection, feedback, thank-you notes) use OpenAI
4. **Graceful degradation**: OpenAI client includes fallbacks for missing API keys or model access issues
5. **Admin dashboard**: Static HTML served at `/admin` endpoint
6. **Lightweight stack**: FastAPI, OpenAI SDK, pydantic - minimal dependencies

### Base Development Pattern

1. Frontend communicates with backend via REST API
2. Backend uses Anthropic Claude for AI operations
3. Multiple AI model providers supported (see .env)
4. Component-based React architecture
5. Vercel deployment configured (see vercel.json)

## Testing Strategy

**MVP:**
- **Manual E2E testing**: `python -m mvp.scripts.test_flow --base-url http://localhost:8080` - Interactive flow that:
  1. Selects email for user (loads from users.json or accepts --user JSON)
  2. Displays selected template, subject, body, rationale
  3. Prompts for user action (clicked or reported)
  4. Shows event processing results, educational feedback, LLM context
  5. Displays learning module assignment with full LangGraph reasoning (gap analysis, module scores, learning path)

- **Automated LangGraph Simulation**: `python -m mvp.scripts.simulate_assignment` - Comprehensive testing framework:
  - Loads 5 detailed test scenarios from `mvp/scripts/test_scenarios.json`
  - Simulates complete flow: user profile → clicked email → LangGraph agent decision
  - Displays detailed LLM reasoning at each of the 4 nodes (Failure Analysis, Gap Identification, Module Ranking, Assignment Generation)
  - Validates actual vs expected outcomes (risk level, modules assigned, priority)
  - Generates comprehensive markdown report with executive summary and validation insights
  - Options: `--scenario N` for single scenario, `--output file.md` for custom report name
  - Example output: `mvp/scripts/full_simulation_report_nov1.md` (5 scenarios, 48% validation success rate, ~125 seconds)

- **Data seeding**: `python -m mvp.scripts.seed` - Creates empty data files if missing

- **Unit tests needed**:
  - `selector.py`: Test complexity targeting logic, scoring algorithm, placeholder substitution
  - `response.py`: Test event-to-action mapping
  - `template_loader.py`: Test parsing of different template formats
  - `educational_feedback.py`: Test fallback generation
  - `langgraph_agents/module_selector/`: Test node outputs, state transitions, fallback handling

**Base:**
- Frontend: No tests currently; suggest Vitest + React Testing Library in `src/__tests__/`
- Backend: No tests; suggest pytest in `python_backend/tests/`

**Testing the MVP manually:**
```bash
# 1. Ensure data files exist
python -m mvp.scripts.seed

# 2. Add a test user to mvp/data/users.json (or use existing)

# 3. Start the API server
python -m mvp.api.main

# 4. Run the interactive test flow (in another terminal)
python -m mvp.scripts.test_flow --base-url http://localhost:8080
# Prompts you to simulate clicks/reports and shows LangGraph reasoning

# 5. Run automated simulation (see LangGraph agent in action)
python -m mvp.scripts.simulate_assignment
# Or test a specific scenario:
python -m mvp.scripts.simulate_assignment --scenario 1

# 6. Try the chatbot
curl -X POST http://localhost:8080/api/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "How do I spot a phishing link?"}'

# 7. Check the admin dashboard
open http://localhost:8080/admin
```

**See detailed testing instructions:** `mvp/docs/MANUAL_TESTING_GUIDE.md`

## Key Implementation Details

### Template System (MVP)

Templates are organized in departmental catalog files with structured markdown format:

```markdown
### Template F001: Vendor Invoice Payment Request
**Metadata:**
- **ID**: VENDOR_INVOICE_F001
- **Complexity**: Medium
- **Category**: BEC / Payment Fraud
- **Target Roles**: Finance, Accounting, Accounts Payable
- **Personalization Level**: High

**Subject**: Re: Outstanding Invoice #[DOC_ID] - Payment Due

**Body**:
```
Hi [FIRST_NAME],

Following up on invoice #[DOC_ID] for [COMPANY_NAME]...
```
```

**Available Placeholders:**
- `[FIRST_NAME]`, `[LAST_NAME]`, `[EMAIL]`
- `[COMPANY_NAME]`, `[DEPARTMENT]`, `[USER_TITLE]`
- `[EMPLOYEE_ID]`, `[MANAGER_NAME]`, `[CEO_NAME]`
- `[DATE + X days]` - Dynamic date calculations
- `[RECENT_TIMESTAMP]`, `[FOREIGN_LOCATION]`
- `[REALISTIC_PARTNER_COMPANY]`, `[PARTNER_CONTACT_NAME]`, `[PARTNER_EMAIL]`
- `[CONTRACT_TYPE]`, `[DOC_ID]`

### Adaptive Complexity System (MVP)

The selector implements adaptive difficulty targeting based on user performance:

1. **First email**: Medium complexity (level 3)
2. **User clicked once**: Stay at Medium, give another chance
3. **Clicked 2+ times**: Reduce to Easy to help them succeed
4. **User successful (reported/ignored) 1-2 times**: Maintain or increase to Hard
5. **Successful 4+ times**: Randomize between Medium, Hard, Very Hard

Templates are scored on:
- **Complexity match** (10 points for target, 5 for adjacent)
- **Role/department match** (8 points for specific roles, 3 for general)
- **Novelty** (4 points for new templates, -5 for recently used)
- **Category bonus** (2 points for job-relevant categories like BEC for finance roles)

Top 5 templates are passed to LLM for final re-ranking based on user context.

### Agent Decision Flow (MVP)

1. **Selection Agent** (`selector.py`):
   - Calculates adaptive complexity target from telemetry
   - Scores all templates using heuristic rules
   - Sends top 5 candidates to LLM for re-ranking
   - Fills all placeholders with user data and randomized values
   - Returns personalized email with rationale

2. **Response Agent** (`response.py`):
   - **reported** → Generate personalized thank-you note via LLM
   - **clicked** → Assign learning modules + generate point-of-click educational feedback
   - **opened/delivered** → No action
   - All events persisted to events.jsonl audit trail

3. **Educational Feedback Agent** (`educational_feedback.py`):
   - Analyzes the specific email that was clicked
   - Generates targeted feedback explaining red flags missed
   - Uses detailed prompt to identify 3-5 specific warning signs
   - Provides actionable tips for similar emails

4. **Learning Assignment Agent** (`assignment.py` with LangGraph):
   - **Primary**: LangGraph Module Selector Agent (4-node intelligent pipeline)
     - Node 1: Analyze failure pattern (attack category, tactics, weaknesses)
     - Node 2: Identify knowledge gaps (primary weakness, risk level, pattern, trend)
     - Node 3: Rank modules (scores 0-100 by relevance: weakness match 40pts, tactics coverage 30pts, difficulty 15pts, prerequisites 10pts, novelty 5pts)
     - Node 4: Generate assignments (1-3 modules with priority, sections, rationale, due dates)
   - **Fallback**: Rule-based assignment if LangGraph unavailable
   - **Output**: Enhanced response with assignments, gap_analysis, learning_path, processing_time_ms
   - Persists assignments to assignments.json

5. **Scheduler Agent** (`scheduler.py`):
   - Filters users by cooldown period (default 7 days)
   - Prioritizes users with more previous clicks
   - Limits daily sends (default 50 per day)
   - Returns eligible user candidates

6. **Chatbot Agent** (`chatbot.py`):
   - Loads all learning modules from `mvp/modules/*.md`
   - Scores modules by keyword overlap with question
   - Sends top 2 modules as context to LLM
   - Returns LLM-generated answer based on module content

### AI Prompts (MVP)

All prompts defined in `mvp/ai/prompts.py`:

1. **selection_prompt**: Provides user context (name, job_title, click history) + top 5 candidates with scores. Asks LLM to pick best template and return JSON with `{"id": "...", "reason": "..."}`

2. **thank_you_prompt**: Generates 1-2 sentence thank-you note to user for reporting phishing, reinforcing best practices

3. **educational_feedback_prompt**: Detailed prompt (~70 lines) asking LLM to:
   - Analyze specific clicked email
   - Identify 3-5 red flags (sender, urgency, links, etc.)
   - Explain social engineering tactic
   - Provide actionable tips
   - Use empathetic, educational tone
   - Keep under 300 words

4. **qa_prompt**: Simple RAG prompt with learning module context + user question, instructing LLM to answer only from provided context

### Template Catalog Organization (MVP)

Templates are organized by department with 3 role-specific + 2 general templates per file:

- **emailtemplate-finance.md**: Finance/Accounting/AP roles (BEC, invoice fraud, wire transfers)
- **emailtemplate-hr.md**: HR/Payroll/Benefits roles (payroll changes, benefits, policy updates)
- **emailtemplate-technology.md**: IT/Engineering/DevOps roles (system alerts, access requests, software updates)
- **emailtemplate.md**: Legacy general templates (if exists)

Each template includes:
- Unique ID (e.g., `VENDOR_INVOICE_F001`, `PAYROLL_DEPOSIT_H001`)
- Complexity level (Easy, Medium, Hard, Very Hard)
- Category (BEC, Credential Harvesting, Tech Support, etc.)
- Target roles
- Personalization level
- Subject line with placeholders
- Body text with placeholders

### Complexity Levels (Base)

5-tier system for phishing sophistication:
1. Basic - Generic with obvious red flags
2. Intermediate - Moderate personalization and urgency
3. Advanced - Department/role-specific targeting
4. Expert - Mimics real company communications
5. Master - AI-generated based on company patterns and seasonal context

## Common Pitfalls & Important Notes

### MVP-Specific

- **Environment Loading**: MVP explicitly loads .env from absolute path `/Users/vikrambandugula/Desktop/dexter/DrPhishSaaS/.env` (see `mvp/api/main.py:24` and `mvp/ai/openai_client.py:17`)
- **Python Module Execution**: Always run as package: `python -m mvp.api.main`, NOT `python mvp/api/main.py`
- **Template Parsing**: Template loader expects `### Template [ID]:` markers, not YAML frontmatter
- **Placeholder Syntax**: Use `[PLACEHOLDER]` in templates, not `{{placeholder}}` or `{placeholder}`
- **OpenAI Client Fallbacks**: Client tries multiple models (configured model → gpt-4o-mini → gpt-4o → gpt-3.5-turbo) and gracefully handles missing API keys
- **Data Persistence**: JSON files are read/written synchronously - no locking, not suitable for high concurrency
- **CORS**: MVP allows all origins (`allow_origins=["*"]`) - tighten for production
- **Admin Dashboard**: Only works if `mvp/admin/` directory exists with index.html

### Base-Specific

- **Port Conflicts**: MVP default 8080, Base backend default 8000, Base frontend 5173
- **CORS**: Base backend only allows localhost:3000 and localhost:5173 origins
- **API Versioning**: Base uses `/api/v1/` prefix; MVP uses `/api/`

### General

- **Model Availability**: MVP defaults to `gpt-4o-mini`; ensure your OpenAI key has access
- **Telemetry Structure**: Complexity calculation relies on `previous_clicks`, `previous_reports`, `previous_successes`, and `total_sent` fields
- **Template IDs**: Must be unique across all departmental template files

## Recent Developments (November 1, 2025)

### LangGraph Module Selector Agent Implementation

Replaced simple rule-based learning assignment with an intelligent 4-node LangGraph agent:

**What Changed:**
- `mvp/engine/assignment.py`: Now invokes LangGraph agent (with fallback to rules)
- Added `mvp/langgraph_agents/module_selector/` directory with complete agent implementation
- Enhanced API response to include gap_analysis, learning_path, module_scores, and processing_time

**Key Features:**
- **Contextual Intelligence**: Considers user role, history, attack complexity, previous training
- **Adaptive Assignment**: Different users get personalized modules for same phishing email
- **Transparent Reasoning**: Shows LLM's analysis at each of 4 decision nodes
- **Graceful Degradation**: Falls back to rule-based if LangGraph import fails

**Validation Results** (from simulation):
- Module Count Match: 100% (always assigns appropriate number)
- Risk Level Match: 80% (correctly identifies critical vs high vs medium)
- Top Module Match: 40% (sometimes picks different but relevant module)
- Overall Success: 48% (12/25 validation checks across 5 test scenarios)

### Complete Learning Module Library

Created 10 comprehensive security training modules (~1,872 lines total):
1. url-inspection (487 lines) - Foundational URL safety
2. email-auth-basics (653 lines) - SPF/DKIM/DMARC authentication
3. credential-protection - Fake logins, password managers, MFA
4. pressure-tactics - Urgency/deadline manipulation
5. bec-awareness - CEO fraud, wire transfer protection
6. social-engineering - Manipulation, pretexting, trust exploitation
7. email-analysis - Advanced header inspection
8. domain-spoofing - Homograph attacks, IDN abuse, punycode
9. safe-attachments - File safety, macros, sandboxing
10. reporting-procedures - Incident response workflows

Each module includes YAML frontmatter (metadata, prerequisites, learning outcomes) and detailed markdown content organized into timed sections.

### Comprehensive Testing Framework

Created `mvp/scripts/simulate_assignment.py` - automated simulation framework:
- Loads test scenarios from `mvp/scripts/test_scenarios.json` (5 detailed scenarios)
- Displays "User did this → LLM reasoned this → Agent decided this" flow
- Shows detailed reasoning at each of 4 LangGraph nodes
- Validates actual vs expected outcomes
- Generates comprehensive markdown reports

**Test Scenarios:**
1. Finance Manager clicking BEC email (first-time, critical risk)
2. HR Coordinator with repeat credential harvesting clicks
3. IT Engineer clicking across multiple attack categories
4. VP Operations (high performer) clicking advanced homograph attack
5. Sales Rep with completed modules clicking social engineering

### Documentation Organization

All project documentation moved to `mvp/docs/`:
- `MANUAL_TESTING_GUIDE.md` - Complete manual testing instructions with curl examples
- `LANGGRAPH_IMPLEMENTATION.md` - Technical details of LangGraph agent architecture
- `AGENTS.md` - Overview of intelligent agent capabilities
- `todo_nov1.md` - Implementation plan and task breakdown

## Defensive Security Context

This codebase implements phishing simulation for **authorized training purposes only**. All features are designed for:
- Employee security awareness training
- Controlled phishing simulations with user consent
- Educational content delivery
- Risk assessment and improvement tracking

Never use for malicious purposes or unauthorized phishing campaigns.
