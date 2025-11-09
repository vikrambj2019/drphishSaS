# Manual Testing Guide - DrPhish SaaS MVP

This guide shows you how to manually test the complete phishing simulation flow from start to finish.

## Prerequisites

1. **Start the API Server**
   ```bash
   python -m mvp.api.main
   ```

   Server will start at: `http://localhost:8080`

   You should see:
   ```
   INFO:     Uvicorn running on http://0.0.0.0:8080 (Press CTRL+C to quit)
   INFO:     Application startup complete.
   ```

## Complete Flow: From Email Selection to Learning Assignment

### Step 1: Health Check

First, verify the API is running and see what LLM model is being used:

```bash
curl http://localhost:8080/health | python -m json.tool
```

**Expected Output:**
```json
{
  "status": "healthy",
  "model": "gpt-4o-mini",
  "timestamp": "2025-11-01T..."
}
```

---

### Step 2: Select a Phishing Email for a User

The selector agent will choose the best template based on user profile and history.

**Request:**
```bash
curl -X POST http://localhost:8080/api/select-email \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "u_finance_001",
    "user_profile": {
      "name": "Alex Chen",
      "email": "alex.chen@acmecorp.com",
      "job_title": "Finance Manager",
      "department": "Finance",
      "company_name": "Acme Corp"
    }
  }' | python -m json.tool
```

**Expected Output:**
```json
{
  "template_id": "ceo-wire",
  "subject": "Urgent: Wire Transfer Needed",
  "from_name": "Sam Rivera",
  "from_email": "ceo@acmecorp-secure.com",
  "body": "Alex,\n\nI need you to process an urgent wire transfer...",
  "personalization_reasoning": "Chose CEO fraud targeting Finance role with urgency tactics...",
  "selected_at": "2025-11-01T..."
}
```

---

### Step 3: Simulate User Action (Click the Email)

When the user clicks the phishing link, record the event:

```bash
curl -X POST http://localhost:8080/api/event \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "u_finance_001",
    "template_id": "ceo-wire",
    "event_type": "clicked"
  }' | python -m json.tool
```

**Expected Output:**
```json
{
  "event_type": "clicked",
  "user_id": "u_finance_001",
  "template_id": "ceo-wire",
  "timestamp": "2025-11-01T...",
  "action": {
    "type": "assign_learning",
    "failure_tags": ["authority", "urgency", "bec"],
    "message": "We detected you clicked a simulated phishing email. Don't worry - this helps us provide targeted training."
  }
}
```

**Note:** The response agent automatically decided to assign learning based on the click event.

---

### Step 4: Assign Learning Modules (LangGraph Agent)

This is where the magic happens! The LangGraph Module Selector Agent will:
1. Analyze the failure pattern
2. Identify knowledge gaps
3. Rank modules by relevance
4. Generate personalized assignments

```bash
curl -X POST http://localhost:8080/api/assign-learning \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "u_finance_001",
    "failure_tags": ["authority", "urgency", "bec"],
    "template_id": "ceo-wire"
  }' | python -m json.tool
```

**Expected Output (with LangGraph Reasoning):**
```json
{
  "user_id": "u_finance_001",
  "assignments": [
    {
      "module_id": "bec-awareness",
      "assigned_at": "2025-11-01T...",
      "priority": "critical",
      "due_date": "2025-11-08",
      "sections_assigned": [
        "ceo-impersonation",
        "authority-verification",
        "wire-fraud",
        "out-of-band-confirmation"
      ],
      "rationale": "User fell for CEO fraud targeting Finance role. BEC awareness is critical for preventing wire transfer fraud.",
      "status": "not_started"
    },
    {
      "module_id": "email-auth-basics",
      "assigned_at": "2025-11-01T...",
      "priority": "critical",
      "due_date": "2025-11-08",
      "sections_assigned": [
        "spf-dkim-dmarc",
        "sender-verification"
      ],
      "rationale": "Needs to learn how to verify sender authenticity using email authentication protocols.",
      "status": "not_started"
    }
  ],
  "gap_analysis": {
    "primary_weakness": "Failure to verify sender authority and authenticate email origin",
    "risk_level": "critical",
    "pattern": "First-time failure on BEC attack",
    "trend": "new",
    "knowledge_gaps": [
      "Email sender verification",
      "Authority confirmation procedures",
      "BEC attack patterns"
    ],
    "recommendation": "Immediate training on BEC awareness and email authentication. Manager notification recommended."
  },
  "learning_path": {
    "sequence": ["bec-awareness", "email-auth-basics"],
    "total_estimated_time": 38,
    "objectives": [
      "Recognize CEO fraud and executive impersonation",
      "Verify authority using out-of-band confirmation",
      "Understand SPF/DKIM/DMARC authentication"
    ]
  },
  "processing_time_ms": 3245.67
}
```

**Key Points:**
- The LangGraph agent provides detailed reasoning for each assignment
- `gap_analysis` shows what the LLM identified as weaknesses
- `learning_path` shows the recommended sequence and objectives
- Processing happens in real-time (~3-4 seconds)

---

### Step 5: Alternative Flows

#### Test a "Report" Event (Good Behavior)

```bash
curl -X POST http://localhost:8080/api/event \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "u_finance_001",
    "template_id": "payroll-update",
    "event_type": "reported"
  }' | python -m json.tool
```

**Expected Output:**
```json
{
  "event_type": "reported",
  "user_id": "u_finance_001",
  "template_id": "payroll-update",
  "timestamp": "2025-11-01T...",
  "action": {
    "type": "thank_you",
    "message": "Great job! You correctly identified and reported a phishing attempt."
  }
}
```

**Note:** No learning assignment for successful reporting!

---

#### Test "Opened" Event (Neutral)

```bash
curl -X POST http://localhost:8080/api/event \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "u_finance_001",
    "template_id": "package-delivery",
    "event_type": "opened"
  }' | python -m json.tool
```

**Expected Output:**
```json
{
  "event_type": "opened",
  "user_id": "u_finance_001",
  "template_id": "package-delivery",
  "timestamp": "2025-11-01T...",
  "action": {
    "type": "none",
    "message": null
  }
}
```

**Note:** Opening an email doesn't trigger any action - only clicks and reports do.

---

### Step 6: Ask the Chatbot About Training

The RAG-based chatbot can answer questions about learning modules:

```bash
curl -X POST http://localhost:8080/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "u_finance_001",
    "question": "How do I verify if an email is really from my CEO?"
  }' | python -m json.tool
```

**Expected Output:**
```json
{
  "user_id": "u_finance_001",
  "question": "How do I verify if an email is really from my CEO?",
  "answer": "To verify if an email is genuinely from your CEO:\n\n1. **Check the sender domain** - Real executives use official company domains (@acmecorp.com), not personal Gmail or suspicious lookalikes.\n\n2. **Use out-of-band confirmation** - Call the CEO (using the number in your corporate directory) or message them via Teams/Slack to confirm the request.\n\n3. **Review email headers** - Check Authentication-Results for SPF/DKIM/DMARC pass status.\n\n4. **Look for red flags** - Urgency, confidentiality requests, unusual channels (WhatsApp/SMS), or requests that bypass normal approval processes.\n\nFor financial transactions, ALWAYS confirm via a secondary channel before taking action.",
  "sources": [
    "bec-awareness (sections: authority-verification, out-of-band-confirmation)",
    "email-auth-basics (sections: sender-verification)"
  ]
}
```

---

## Verification Checklist

After running through the above steps, verify:

- [ ] API server starts without errors
- [ ] Health endpoint returns correct model info
- [ ] Email selection returns personalized content
- [ ] Click event triggers learning assignment
- [ ] Report event triggers thank-you (no assignment)
- [ ] Open event triggers no action
- [ ] Learning assignment includes:
  - [ ] Module IDs from actual catalog
  - [ ] Detailed gap analysis with LLM reasoning
  - [ ] Specific sections assigned
  - [ ] Rationale for each module
  - [ ] Priority and due dates
- [ ] Chatbot answers questions using module content

---

## Using the Test Flow Script

For automated testing of the full flow, use the built-in test script:

```bash
python -m mvp.scripts.test_flow --base-url http://localhost:8080
```

This will:
1. Create a test user
2. Select an email template
3. Simulate a click event
4. Assign learning modules
5. Display full LangGraph reasoning
6. Show all assignments and learning path

---

## Viewing Data

All data is stored in JSON files under `mvp/data/`:

```bash
# View all users
cat mvp/data/users.json | python -m json.tool

# View telemetry (email send/click/report history)
cat mvp/data/telemetry.json | python -m json.tool

# View learning assignments
cat mvp/data/assignments.json | python -m json.tool

# View detailed event log
cat mvp/data/events.jsonl
```

---

## Troubleshooting

### Server won't start
- Check that port 8080 is not in use: `lsof -i :8080`
- Verify `.env` file exists with `OPENAI_API_KEY` set

### No modules returned in assignment
- Check that modules exist: `ls mvp/modules/`
- Verify YAML frontmatter is valid in module files

### LangGraph agent errors
- Check OPENAI_API_KEY is valid
- Review error details in server logs
- System will gracefully fall back to rule-based assignment

### JSON parsing errors
- Ensure curl commands use proper JSON formatting
- Use `python -m json.tool` to pretty-print responses
- Check for missing commas or quotes in request payloads

---

## What Makes This Special

The LangGraph Module Selector Agent provides:

✅ **Contextual Analysis** - Considers user role, history, and attack complexity
✅ **Adaptive Assignment** - Different users get different modules for the same email
✅ **Transparent Reasoning** - Shows exactly why each module was assigned
✅ **Learning Paths** - Sequences modules for optimal knowledge building
✅ **Risk Assessment** - Identifies critical vs. medium risk scenarios
✅ **Graceful Degradation** - Falls back to rules if LLM fails

Traditional systems use simple if/else logic. This system uses AI to make intelligent, personalized decisions.
