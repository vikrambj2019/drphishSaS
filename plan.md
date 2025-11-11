Phase 1: Email Infrastructure 🔴 (Critical Path)
1.1 SendGrid Setup

 Create SendGrid account (free tier: 100 emails/day)
 Verify sender email address (e.g., phishing@drphish.com or your domain)
 Get API key from SendGrid dashboard
 Add API key to environment variables (SENDGRID_API_KEY)
 Install SendGrid Python SDK: pip install sendgrid

1.2 Domain Configuration (Optional but Recommended)

 Set up custom domain in SendGrid (e.g., noreply@drphish.com)
 Add DNS records (SPF, DKIM, DMARC) - SendGrid provides these
 Wait for domain verification (~24 hours)
 MVP Shortcut: Use @sendgrid.net sender for now, do domain later

1.3 Tracking Infrastructure

 Design tracking URL structure: https://yourapp.com/track/{email_id}/{action}
 Create tracking link generator function
 Create tracking pixel (1x1 transparent GIF) for "opened" events
 Add tracking pixel to email templates


Phase 2: New API Endpoints 🟠 (Must Have)
2.1 Email Sending Endpoint
pythonPOST /api/send-email

 Create endpoint in mvp/api/routes.py
 Input schema: user_id, template_id, recipient_email
 Call /api/select-email internally (or receive pre-selected template)
 Inject tracking links into email body
 Inject tracking pixel for opens
 Send via SendGrid API
 Store sent email metadata (campaign_id, sent_at, tracking_urls)
 Return: email_id, status, tracking_url
 Error handling: SendGrid failures, invalid emails

2.2 Tracking Endpoint (Email Click Handler)
pythonGET /track/{email_id}/click

 Create endpoint in mvp/api/routes.py
 Extract email_id from URL
 Look up user_id and template_id from email metadata
 Call /api/event with event: "clicked"
 Redirect to educational landing page OR show point-of-click training
 Log click timestamp

2.3 Tracking Endpoint (Email Open Handler)
pythonGET /track/{email_id}/open

 Create endpoint in mvp/api/routes.py
 Return 1x1 transparent GIF
 Extract email_id from URL
 Call /api/event with event: "opened"
 Log open timestamp

2.4 User Dashboard Endpoint
pythonGET /api/user/{user_id}/dashboard

 Create endpoint in mvp/api/routes.py
 Return: assigned modules, completion status, click history, next steps
 Include: modules_assigned, modules_completed, total_clicks, last_click_date

2.5 Module Completion Endpoint
pythonPOST /api/module/{module_id}/complete

 Create endpoint in mvp/api/routes.py
 Input: user_id, quiz_score (optional), time_spent
 Update module status to "completed"
 Store completion timestamp
 Return: next recommended module (if any)

2.6 Campaign Orchestrator (Optional but Clean)
pythonPOST /api/launch-campaign

 Combines select-email + send-email in one call
 Input: user_id or user_ids[] for batch
 Orchestrates full flow: select → send → track setup
 Return: campaign summary with all email_ids


Phase 3: Data Persistence 🟡 (Required for Working MVP)
3.1 Email Tracking Database

 Create sent_emails table/collection:

email_id (primary key)
user_id
template_id
sent_at
opened_at (nullable)
clicked_at (nullable)
reported_at (nullable)
tracking_url
status (sent/opened/clicked/reported)



3.2 Module Assignment & Progress Database

 Create user_module_assignments table:

user_id
module_id
assigned_at
completed_at (nullable)
status (not_started/in_progress/completed)
quiz_score (nullable)
time_spent (nullable)



3.3 User Event History

 Create user_events table (if not exists):

event_id
user_id
template_id
event_type (opened/clicked/reported/delivered)
timestamp
metadata (JSON)



3.4 Choose Database

 Option A: SQLite for MVP (zero setup, file-based)
 Option B: PostgreSQL (production-ready, more setu