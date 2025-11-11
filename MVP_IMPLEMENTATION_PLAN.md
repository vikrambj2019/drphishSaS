# MVP Implementation Plan - Required Only

**Status**: Ready to implement
**Current State**: LangGraph agent, learning modules, and API foundation complete
**Goal**: Live phishing simulation with real email sending

---

## ✅ Already Complete

- [x] LangGraph Module Selector Agent (4-node intelligent pipeline)
- [x] 10 learning modules (~1,872 lines)
- [x] Basic API endpoints (select-email, event, assign-learning, chat)
- [x] Simulation & testing framework
- [x] Documentation

---

## 🔴 Phase 1: Email Infrastructure (Critical)

### 1.1 SendGrid Setup
- [ ] Create SendGrid account (free tier: 100 emails/day)
- [ ] Verify sender email address
- [ ] Get API key from SendGrid dashboard
- [ ] Add `SENDGRID_API_KEY` to `.env`
- [ ] Install SendGrid: `pip install sendgrid`

**Files to modify:**
- `.env` - Add SENDGRID_API_KEY
- `mvp/engine/mailer.py` - Replace mock with real SendGrid calls

### 1.2 Tracking Infrastructure
- [ ] Design tracking URL: `https://yourapp.com/track/{email_id}/{action}`
- [ ] Create tracking link generator function
- [ ] Create tracking pixel (1x1 transparent GIF) for opens
- [ ] Add tracking pixel to email templates

**New files:**
- `mvp/engine/tracking.py` - URL generation and pixel creation

---

## 🟠 Phase 2: New API Endpoints (Must Have)

### 2.1 Email Sending Endpoint
```python
POST /api/send-email
```
- [ ] Create endpoint in `mvp/api/routes.py`
- [ ] Input: `user_id`, `template_id`, `recipient_email`
- [ ] Inject tracking links into email body
- [ ] Inject tracking pixel for opens
- [ ] Send via SendGrid API
- [ ] Store sent email metadata
- [ ] Return: `email_id`, `status`, `tracking_url`

**Schema:**
```python
class SendEmailRequest(BaseModel):
    user_id: str
    template_id: str
    recipient_email: str

class SendEmailResponse(BaseModel):
    email_id: str
    status: str  # "sent", "failed"
    tracking_url: str
    sent_at: str
```

### 2.2 Click Tracking Endpoint
```python
GET /track/{email_id}/click
```
- [ ] Create endpoint in `mvp/api/routes.py`
- [ ] Look up `user_id` and `template_id` from email metadata
- [ ] Call `/api/event` with `event: "clicked"`
- [ ] Redirect to educational landing page
- [ ] Log click timestamp

### 2.3 Open Tracking Endpoint
```python
GET /track/{email_id}/open
```
- [ ] Create endpoint in `mvp/api/routes.py`
- [ ] Return 1x1 transparent GIF
- [ ] Call `/api/event` with `event: "opened"`
- [ ] Log open timestamp

### 2.4 User Dashboard Endpoint
```python
GET /api/user/{user_id}/dashboard
```
- [ ] Create endpoint in `mvp/api/routes.py`
- [ ] Return: assigned modules, completion status, click history
- [ ] Schema: `modules_assigned`, `modules_completed`, `total_clicks`, `next_steps`

### 2.5 Module Completion Endpoint
```python
POST /api/module/{module_id}/complete
```
- [ ] Create endpoint in `mvp/api/routes.py`
- [ ] Input: `user_id`, `time_spent`
- [ ] Update module status to "completed"
- [ ] Store completion timestamp
- [ ] Return: next recommended module

**New files:**
- Update `mvp/api/routes.py` with 5 new endpoints
- Update `mvp/engine/store.py` with email tracking functions

---

## 🟡 Phase 3: Data Persistence (Required)

### 3.1 Email Tracking Storage
- [ ] Extend `mvp/data/` structure
- [ ] Create `sent_emails.json`:
```json
{
  "email_id": {
    "user_id": "u_001",
    "template_id": "ceo-wire",
    "sent_at": "2025-11-01T10:00:00Z",
    "opened_at": null,
    "clicked_at": null,
    "reported_at": null,
    "tracking_url": "https://app.com/track/email123/click",
    "status": "sent"
  }
}
```

### 3.2 Module Progress Storage
- [ ] Extend `mvp/data/assignments.json` to include:
  - `completed_at` timestamp
  - `status` (not_started/in_progress/completed)
  - `time_spent` in minutes

### 3.3 Storage Functions
- [ ] Add to `mvp/engine/store.py`:
  - `save_sent_email(email_id, metadata)`
  - `get_sent_email(email_id)`
  - `update_email_event(email_id, event_type, timestamp)`
  - `update_module_completion(user_id, module_id, completed_at)`

**Files to modify:**
- `mvp/engine/store.py` - Add email tracking functions
- `mvp/data/sent_emails.json` - New file (created on first send)

---

## 🟢 Phase 4: Email Templates (Content)

### 4.1 Template Updates
- [ ] Add tracking placeholders to all templates:
  - `{{tracking_link}}` for primary CTA
  - `{{tracking_pixel}}` at end of body
- [ ] Ensure templates are HTML format
- [ ] Test rendering with substitutions

**Files to modify:**
- `mvp/templates/emailtemplate-finance.md`
- `mvp/templates/emailtemplate-hr.md`
- `mvp/templates/emailtemplate-technology.md`

### 4.2 Landing Page (Post-Click)
- [ ] Create `mvp/templates/landing_page.html`
- [ ] Show "You clicked a phishing link!" message
- [ ] Display red flags the user missed
- [ ] Link to assigned training modules
- [ ] Create endpoint to serve landing page: `GET /landing/{email_id}`

**New files:**
- `mvp/templates/landing_page.html`
- Add `/landing/{email_id}` endpoint to `routes.py`

---

## 🔵 Phase 5: Scheduler Integration (Automation)

### 5.1 Campaign Automation
- [ ] Update `/api/schedule/daily` to return campaign-ready users
- [ ] Create scheduler script in `mvp/scripts/run_campaign.py`:
  - Call `/api/schedule/daily`
  - For each user → `/api/send-email`
  - Log campaign execution
- [ ] Add manual trigger: `POST /api/schedule/execute`

**New files:**
- `mvp/scripts/run_campaign.py` - Campaign orchestration script

---

## ✅ Phase 6: Testing (Validation)

### 6.1 Integration Tests
- [ ] Test end-to-end: select → send → click → assign → complete
- [ ] Send test email to yourself
- [ ] Click tracking link, verify event logged
- [ ] Check module assigned correctly
- [ ] Complete module, verify progress updated

### 6.2 Edge Cases
- [ ] Handle SendGrid API failures gracefully
- [ ] Handle invalid email addresses
- [ ] Handle duplicate clicks
- [ ] Handle missing templates/users

**New files:**
- `mvp/scripts/test_email_flow.py` - E2E integration test

---

## 🎨 Phase 7: Admin Dashboard (Visibility)

### 7.1 Dashboard Updates
- [ ] Update `mvp/admin/index.html` to show:
  - Campaign statistics (sent/opened/clicked/reported)
  - Recent email activity
  - User progress overview
- [ ] Add endpoint: `GET /api/admin/stats`
- [ ] Display real-time tracking data

**Files to modify:**
- `mvp/admin/index.html`
- `mvp/api/routes.py` - Add `/api/admin/stats` endpoint

---

## 📚 Phase 8: Documentation & Config

### 8.1 Environment Setup
- [ ] Update `.env.example`:
```bash
SENDGRID_API_KEY=your_key_here
BASE_URL=http://localhost:8080
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
```

- [ ] Document in README.md:
  - SendGrid setup instructions
  - Email sending workflow
  - Tracking infrastructure

### 8.2 Update CLAUDE.md
- [ ] Add email sending architecture
- [ ] Document new API endpoints
- [ ] Update testing section with email flow

---

## 🎯 MVP Definition of Done

**Minimum Viable Demo:**
- ✅ User receives phishing email via SendGrid
- ✅ User clicks link → tracked via `/track/{email_id}/click`
- ✅ Click triggers `/api/event` → `/api/assign-learning` (LangGraph)
- ✅ User views assigned modules via `/api/user/{user_id}/dashboard`
- ✅ User marks module complete via `/api/module/{module_id}/complete`
- ✅ Admin sees campaign stats in dashboard

---

## 📊 Implementation Order (Priority)

1. **Phase 1** - SendGrid setup (2 hours)
2. **Phase 3** - Data persistence (1 hour)
3. **Phase 2** - New API endpoints (3 hours)
4. **Phase 4** - Template updates (1 hour)
5. **Phase 6** - Testing (2 hours)
6. **Phase 5** - Scheduler (1 hour)
7. **Phase 7** - Admin dashboard (2 hours)
8. **Phase 8** - Documentation (1 hour)

**Total Estimated Time: ~13 hours**

---

## 🚫 Excluded from MVP (Optional)

- ❌ Custom domain configuration (can use @sendgrid.net)
- ❌ SendGrid webhooks (we have our own tracking)
- ❌ Database migration to PostgreSQL/MongoDB (JSON files work for MVP)
- ❌ Campaign orchestrator endpoint (can be added later)
- ❌ Quiz scores in module completion
- ❌ Advanced admin analytics

---

## Next Step

**Start with Phase 1.1: SendGrid Setup**

Ready to begin when you are! 🚀
