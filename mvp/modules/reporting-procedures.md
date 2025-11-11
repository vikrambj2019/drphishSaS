---
id: reporting-procedures
title: When & How to Report Phishing
description: Learn to recognize phishing and report it properly
difficulty: beginner
estimated_time_minutes: 8
tags: [reporting, incident-response, red-flags]
prerequisites: []
learning_outcomes:
  - Use the red flag checklist to identify phishing
  - Understand internal reporting procedures
  - Learn incident response workflow
sections:
  - id: red-flag-checklist
    title: Red Flag Checklist
    duration_minutes: 3
  - id: reporting-process
    title: Internal Reporting Process
    duration_minutes: 3
  - id: incident-response
    title: Incident Response Workflow
    duration_minutes: 2
---

# Red Flag Checklist

Run through this checklist before interacting with any suspicious message:

- **Sender mismatch:** Display name says “HR” but the email is `hr-support@external-mail.com`.
- **Urgent request:** Immediate action, threats of account lockout, or penalties.
- **Unexpected attachments or links:** Especially if you weren’t expecting a document or DocuSign.
- **Generic greeting or tone shift:** “Dear Customer” from an internal department, or writing style unlike the sender.
- **Technical anomalies:** Poor grammar, odd formatting, or domains that almost—but not quite—match official ones.

If you hit two or more red flags, treat the message as suspicious and report it. Do not reply, click, or forward to coworkers.

# Internal Reporting Process

Follow the steps below to ensure security receives the evidence they need:

1. **Use the “Report Phish” button** in Outlook or Gmail. This forwards the original email with full headers and quarantines it from your inbox.  
2. **If the button is unavailable**, forward the message to `security@company.com` as an attachment (`Forward as Attachment` in Outlook).  
3. **Add context in the body:** note why it looked suspicious, whether you clicked anything, and if credentials were entered.  
4. **For SMS or voice scams,** take a screenshot or write down the phone number and message, then email it to the security inbox.

### After reporting

- The security team will confirm receipt and advise next steps.
- If you clicked a link or opened an attachment, expect instructions on password resets, device scans, or incident documentation.
- You are never punished for reporting in good faith, even if you interacted with the message.

# Incident Response Workflow

Understanding what happens after you report builds confidence in the process:

1. **Triage:** Security analysts review the submission, extract indicators (URLs, hashes, sender IPs), and classify severity.
2. **Containment:** If malicious, they block the sender/domain, update email filters, and notify affected users.
3. **Eradication & Recovery:** IT assists with device scans, account resets, or data restoration if needed.
4. **Feedback:** Security shares “phish findings” summaries so you know what to watch for next time.

### Your role

- **Report quickly.** Early reports limit the blast radius.
- **Provide details.** Mention if coworkers received similar messages.
- **Stay available.** Security may need follow-up information.

Consistent reporting keeps the organization’s telemetry rich, helping automated defenses learn faster and protecting everyone from future phishing waves.
