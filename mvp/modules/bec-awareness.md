---
id: bec-awareness
title: Business Email Compromise (BEC) Awareness
description: Understand CEO fraud, wire transfer scams, and authority verification
difficulty: intermediate
estimated_time_minutes: 18
tags: [bec, ceo-fraud, wire-transfer, authority, financial]
prerequisites: [email-auth-basics]
learning_outcomes:
  - Recognize CEO fraud and executive impersonation
  - Understand authority verification procedures
  - Learn wire transfer fraud prevention
  - Master out-of-band confirmation techniques
sections:
  - id: ceo-impersonation
    title: CEO Fraud & Executive Impersonation
    duration_minutes: 5
  - id: authority-verification
    title: Authority Verification Procedures
    duration_minutes: 5
  - id: wire-fraud
    title: Wire Transfer Fraud Patterns
    duration_minutes: 4
  - id: out-of-band-confirmation
    title: Out-of-Band Confirmation
    duration_minutes: 4
---

# CEO Fraud & Executive Impersonation

Business Email Compromise (BEC) frequently starts with someone impersonating senior leadership. The attacker weaponizes hierarchy: if the “CEO” asks, people act fast.

### Red flags

- **Display name spoofing:** `Satya Nadella <satya@microsoft-leadership.com>` – the name looks right, the domain doesn’t.
- **Sent from mobile:** Faux footers such as “Sent from my iPad” mask poor formatting and spelling.
- **Tone mismatch:** Leaders rarely request secrecy or personal favors (“Keep this between us”).
- **Unusual channel:** Executives don’t ask for finance actions over personal Gmail, WhatsApp, or SMS.

### Defend with verification

1. Check the sender domain carefully—even a single character off is enough (`@company.co` vs `@company.com`).
2. Review the signature block; legitimate executives follow brand templates.
3. Cross-reference with past emails. Compare writing style, capitalization, and typical greeting.
4. Call or message the executive (or their admin) using known contact details before taking action.

# Authority Verification Procedures

Attackers mimic legal, HR, or compliance teams to invoke policy pressure.

### Build a verification checklist

- **Confirm the request exists in official tools.** If HR asks for employee data, there should be a ServiceNow/Jira ticket.
- **Validate escalation paths.** Real compliance reviews copy relevant managers and legal—not just you.
- **Check distribution lists.** Messages sent to unusual combinations of recipients (e.g., only you in finance) deserve scrutiny.

### Implement guardrails

- Maintain a contact list for finance, HR, legal, and executive assistants. Require dual verification for sensitive requests.
- Train teams to reject instructions that bypass established approval workflows.
- Document all approvals inside the ERP or ticketing system so auditors can track legitimate actions.

# Wire Transfer Fraud Patterns

Wire fraud remains the highest-dollar BEC loss category.

Common tactics:

- **Last-minute account change:** “Our bank details changed today; use this new routing number.”
- **Vendor impersonation:** Attackers imitate suppliers, often after compromising upstream inboxes.
- **Invoice tampering:** Legitimate invoices altered to reroute payments.

### Control framework

1. Require multi-person approval for any new bank instructions, even for existing vendors.
2. Verify changes via phone (call the number on the original contract, not the email).
3. Store vendor banking details in a central system and restrict edits to trained staff.
4. Flag urgent, after-hours requests as high risk—most finance teams operate within business hours.

# Out-of-Band Confirmation

Out-of-band (OOB) verification means using a different channel than the original request. It is the most effective BEC safeguard.

### OOB examples

- Call the requester with the number saved in your corporate directory.
- Confirm via secure chat (Teams/Slack) using an existing conversation thread.
- For vendors, request a video call or confirm via the billing portal you already use.

### Make OOB a policy

- Document that **no financial transaction** occurs without OOB confirmation.
- Equip staff with a simple script: “Per policy, I need to confirm this through a secondary channel.”
- Celebrate and publicize “good catches” to reinforce culture and reduce stigma around double-checking executives.

By combining vigilant email inspection, strict process controls, and reliable out-of-band verification, teams can neutralize BEC attempts before money or data leaves the company.
