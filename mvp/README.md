# DrPhish MVP - AI-Powered Phishing Simulation & Training Platform

An intelligent phishing simulation system with real email delivery, tracking, and AI-driven personalized learning assignments using LangGraph.

## Features

- **Real Email Delivery**: SendGrid integration for authentic phishing simulations
- **Click & Open Tracking**: Track user interactions with tracking pixels and links
- **AI-Powered Learning**: LangGraph-based 4-node agent for intelligent module selection
- **Personalized Templates**: 35+ role-specific phishing templates with difficulty levels
- **Educational Modules**: 10 comprehensive security awareness modules
- **Admin Dashboard**: Real-time campaign analytics and user risk assessment
- **Educational Landing Page**: Contextual feedback when users click phishing links

---

## Quick Start

### 1. Prerequisites

- Python 3.11+
- SendGrid account (free tier: 100 emails/day)
- OpenAI API key

### 2. SendGrid Setup

1. Create account at [sendgrid.com](https://sendgrid.com)
2. Verify a sender email:
   - Go to Settings > Sender Authentication
   - Complete Single Sender Verification
   - Verify the email address
3. Create API key:
   - Go to Settings > API Keys
   - Create API Key with "Full Access"
   - Save the key (starts with `SG.`)

### 3. Environment Configuration

Copy the environment template:
```bash
cp mvp/.env.example /Users/vikrambandugula/Desktop/dexter/DrPhishSaaS/.env
```

Edit `.env` with your credentials:
```bash
# Required
OPENAI_API_KEY=sk-your-openai-key
SENDGRID_API_KEY=SG.your-sendgrid-key
SENDGRID_FROM_EMAIL=verified@yourdomain.com
SENDGRID_FROM_NAME=DrPhish Security Training

# For testing (doesn't actually send)
SENDGRID_SANDBOX_MODE=true

# For production (actually sends emails)
SENDGRID_SANDBOX_MODE=false

# Server configuration
PORT=8080
BASE_URL=http://localhost:8080
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

Required packages:
- `fastapi` - API framework
- `uvicorn` - ASGI server
- `openai` - AI model integration
- `sendgrid` - Email delivery
- `langgraph` - Agent orchestration
- `python-dotenv` - Environment management
- `pydantic` - Data validation

### 5. Run the Server

```bash
python -m mvp.api.main
```

Server starts at `http://localhost:8080`

Access points:
- API docs: `http://localhost:8080/docs`
- Health check: `http://localhost:8080/health`
- Admin dashboard: `http://localhost:8080/admin/`

---

## Architecture

### Directory Structure

```
mvp/
├── api/
│   ├── main.py              # FastAPI application entry point
│   └── routes.py            # API endpoint definitions
├── engine/
│   ├── selector.py          # Template selection logic
│   ├── response.py          # Event handling & action decisions
│   ├── assignment.py        # Learning module assignment
│   ├── scheduler.py         # Daily campaign scheduling
│   ├── chatbot.py           # RAG-based Q&A system
│   ├── mailer.py            # SendGrid email delivery
│   ├── tracking.py          # Tracking URL & pixel generation
│   ├── store.py             # JSON-based data persistence
│   └── template_loader.py   # Markdown template parser
├── langgraph_agents/
│   └── module_selector/     # 4-node LangGraph agent
│       ├── graph.py         # Agent graph definition
│       ├── nodes.py         # Individual agent nodes
│       └── state.py         # Agent state management
├── templates/               # Phishing email templates (35+)
│   ├── emailtemplate-finance.md
│   ├── emailtemplate-hr.md
│   ├── emailtemplate-technology.md
│   └── ...
├── modules/                 # Learning content (10 modules)
│   ├── url-inspection.md
│   ├── email-authentication.md
│   ├── bec-awareness.md
│   └── ...
├── data/                    # JSON storage (created at runtime)
│   ├── users.json
│   ├── telemetry.json
│   ├── assignments.json
│   ├── sent_emails.json
│   └── events.jsonl
├── admin/
│   └── index.html           # Admin dashboard UI
└── scripts/                 # Testing & utilities
    ├── test_all_phases.py   # Comprehensive phase testing
    └── seed.py              # Seed initial data
```

### Email Sending Workflow

```
1. Select Template
   POST /api/select-email
   └─> AI ranks templates based on user profile & history
   └─> Personalizes with user data (name, job_title, company)

2. Send Email
   POST /api/send-email
   └─> Injects tracking pixel: /track/{email_id}/open
   └─> Injects tracking link: /track/{email_id}/click
   └─> Sends via SendGrid API
   └─> Stores metadata in sent_emails.json

3. User Opens Email
   GET /track/{email_id}/open
   └─> Returns 1x1 transparent GIF
   └─> Updates opened_at timestamp

4. User Clicks Link
   GET /track/{email_id}/click
   └─> Records click event
   └─> Redirects to landing page: /landing?email_id={id}

5. Landing Page
   GET /landing?email_id={email_id}
   └─> Shows educational feedback
   └─> Displays red flags missed
   └─> Shows assigned training modules

6. Assign Learning
   (Triggered automatically after click)
   └─> LangGraph agent analyzes failure
   └─> Assigns personalized modules
   └─> Stores in assignments.json

7. View Dashboard
   GET /api/user/{user_id}/dashboard
   └─> Shows user stats & assignments

8. Complete Module
   POST /api/module/{module_id}/complete
   └─> Marks module as completed
   └─> Updates user progress
```

### Tracking Infrastructure

**Tracking Pixel (Email Opens)**:
- 1x1 transparent GIF embedded in email HTML
- URL format: `http://localhost:8080/track/{email_id}/open`
- Records `opened_at` timestamp in `sent_emails.json`

**Tracking Link (Email Clicks)**:
- Replaces `{{tracking_link}}` placeholder in templates
- URL format: `http://localhost:8080/track/{email_id}/click`
- Records `clicked_at` timestamp
- Redirects to educational landing page

**Landing Page**:
- Shows contextual security awareness message
- Displays specific red flags from the phishing email
- Lists assigned training modules
- Provides "Start Training" CTA

---

## API Endpoints

### Email Operations

#### `POST /api/select-email`
Select and personalize a phishing template for a user.

**Request**:
```json
{
  "user": {
    "id": "user_123",
    "name": "John Doe",
    "job_title": "Finance Manager"
  },
  "telemetry": {
    "previous_clicks": 2,
    "avg_read_seconds": 45.0,
    "last_template_ids": ["INVOICE_F001"]
  }
}
```

**Response**:
```json
{
  "template_id": "VENDOR_INVOICE_F001",
  "subject": "Re: Outstanding Invoice #DOC-123456 - Payment Due",
  "body_html": "<html>...</html>",
  "body_text": "Plain text version..."
}
```

#### `POST /api/send-email`
Send a phishing simulation email via SendGrid.

**Request**:
```json
{
  "user_id": "user_123",
  "recipient_email": "john@company.com",
  "template_id": "VENDOR_INVOICE_F001",
  "subject": "Re: Outstanding Invoice",
  "body_html": "<html>...</html>"
}
```

**Response**:
```json
{
  "email_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "sent",
  "tracking_urls": {
    "open": "http://localhost:8080/track/{email_id}/open",
    "click": "http://localhost:8080/track/{email_id}/click"
  },
  "send_result": {
    "method": "sendgrid",
    "status_code": 200,
    "sandbox_mode": true
  }
}
```

### Tracking Endpoints

#### `GET /track/{email_id}/open`
Track email open event (returns 1x1 GIF).

**Response**: `image/gif` (1x1 transparent pixel)

#### `GET /track/{email_id}/click`
Track email click event (redirects to landing page).

**Response**: `HTTP 302` redirect to `/landing?email_id={email_id}`

#### `GET /landing?email_id={email_id}`
Display educational landing page after click.

**Response**: HTML page with security awareness content

### User & Training Endpoints

#### `GET /api/user/{user_id}/dashboard`
Get user's phishing statistics and assigned modules.

**Response**:
```json
{
  "user": {
    "id": "user_123",
    "name": "John Doe",
    "job_title": "Finance Manager"
  },
  "stats": {
    "total_sent": 5,
    "total_opened": 4,
    "total_clicked": 2,
    "click_rate": 40.0,
    "report_rate": 20.0
  },
  "assignments": [
    {
      "module_id": "url-inspection",
      "priority": "critical",
      "status": "not_started"
    }
  ],
  "risk_score": "medium"
}
```

#### `POST /api/module/{module_id}/complete`
Mark a training module as completed.

**Request**:
```json
{
  "user_id": "user_123",
  "module_id": "url-inspection",
  "section_ids": ["basics", "red-flags"],
  "score": 92.5,
  "time_spent_seconds": 480
}
```

### Admin Endpoints

#### `GET /api/admin/stats`
Get comprehensive campaign statistics.

**Response**:
```json
{
  "campaign_stats": {
    "total_sent": 50,
    "total_opened": 40,
    "total_clicked": 15,
    "open_rate": 80.0,
    "click_rate": 30.0
  },
  "recent_activity": [...],
  "user_stats": [...],
  "template_usage": {...},
  "system_health": {...}
}
```

---

## Admin Dashboard

Access at: `http://localhost:8080/admin/`

Features:
- **Campaign Stats**: Total sent, opened, clicked, reported
- **User Risk Analysis**: Identify high-risk users
- **Template Performance**: Click rates per template
- **Training Progress**: Module completion rates
- **Recent Activity**: Last 20 email events
- **System Health**: Storage sizes, SendGrid status

Auto-refreshes every 30 seconds.

---

## Testing

### Run Comprehensive Test Suite

Single unified test script that validates all MVP functionality:

```bash
python -m mvp.scripts.test_all_phases
```

**Tests Phases 1-4:**
- **Phase 1**: SendGrid configuration and API key validation
- **Phase 2**: All API endpoints (select-email, send-email, tracking, dashboard, module completion)
- **Phase 3**: Data persistence (JSON storage verification)
- **Phase 4**: Landing page rendering and template tracking

**Output**: Detailed pass/fail report with statistics and recommendations

### Manual Testing

1. **Start server**:
   ```bash
   python -m mvp.api.main
   ```

2. **Select template**:
   ```bash
   curl -X POST http://localhost:8080/api/select-email \
     -H "Content-Type: application/json" \
     -d '{
       "user": {
         "id": "test_user",
         "name": "Test User",
         "job_title": "Manager"
       },
       "telemetry": {
         "previous_clicks": 0,
         "avg_read_seconds": 30.0,
         "last_template_ids": []
       }
     }'
   ```

3. **Send email** (use template from step 2):
   ```bash
   curl -X POST http://localhost:8080/api/send-email \
     -H "Content-Type: application/json" \
     -d '{
       "user_id": "test_user",
       "recipient_email": "your-verified-email@domain.com",
       "template_id": "VENDOR_INVOICE_F001",
       "subject": "Test Subject",
       "body_html": "<p>Test email with {{tracking_link}}</p>"
     }'
   ```

4. **View dashboard**:
   ```bash
   open http://localhost:8080/admin/
   ```

---

## Data Storage

Uses JSON files for simplicity (no database required):

- **users.json**: User profiles and metadata
- **telemetry.json**: User interaction history
- **assignments.json**: Learning module assignments
- **sent_emails.json**: Email tracking metadata
- **events.jsonl**: Audit log (append-only)

Files are created automatically in `mvp/data/` on first run.

---

## Configuration Options

### Sandbox Mode

**Testing (recommended initially)**:
```bash
SENDGRID_SANDBOX_MODE=true
```
- Validates email format and content
- Does NOT actually send emails
- Returns success status
- Safe for development

**Production**:
```bash
SENDGRID_SANDBOX_MODE=false
```
- Actually sends emails to recipients
- Use with caution
- Ensure proper user consent

### Scheduling

Control email frequency:
```bash
SEND_COOLDOWN_DAYS=7        # Min days between emails to same user
DAILY_SEND_LIMIT=50          # Max emails per day
```

### Base URL

For production deployment:
```bash
BASE_URL=https://training.yourcompany.com
```
Tracking URLs will use this base.

---

## LangGraph Agent

4-node intelligent module selector:

1. **Failure Analysis**: Categorizes phishing template type
2. **Gap Identification**: Identifies specific knowledge gaps
3. **Module Ranking**: Scores all 10 modules for relevance
4. **Assignment Generation**: Creates prioritized learning plan

Uses OpenAI GPT-4o-mini by default for fast, cost-effective decisions.

---

## Security Notes

This is a **defensive security tool** for authorized training purposes only:
- Obtain explicit user consent before sending simulations
- Clearly identify training emails in follow-up communications
- Ensure compliance with organizational security policies
- Never use for malicious purposes or unauthorized testing

---

## Troubleshooting

### SendGrid 401 Unauthorized
- Verify API key is correct and has "Full Access"
- Check key is in `.env` file (not `.env.example`)
- Ensure no extra spaces or quotes around key

### SendGrid 403 Sender Verify
- Sender email must be verified in SendGrid
- Complete Single Sender Verification process
- Allow up to 10 minutes for verification to propagate

### Port Already in Use
```bash
# Kill process on port 8080
lsof -ti:8080 | xargs kill -9

# Or use a different port
PORT=8081 python -m mvp.api.main
```

### Module Not Found Errors
```bash
# Run from project root
cd /Users/vikrambandugula/Desktop/dexter/DrPhishSaaS
python -m mvp.api.main
```

---

## API Documentation

Interactive API docs available at:
- Swagger UI: `http://localhost:8080/docs`
- ReDoc: `http://localhost:8080/redoc`

---

## License

This software is for authorized security training and educational purposes only.

---

## Support

For issues or questions, refer to:
- `MVP_IMPLEMENTATION_PLAN.md` - Implementation details
- `mvp/docs/` - Additional documentation
- API docs at `/docs` endpoint
