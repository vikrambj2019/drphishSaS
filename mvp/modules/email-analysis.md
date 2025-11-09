---
id: email-analysis
title: Deep Email Analysis
description: Advanced email header inspection and forensic analysis
difficulty: advanced
estimated_time_minutes: 20
tags: [headers, forensics, reply-to, forwarding, email-threading]
prerequisites: [email-auth-basics, sender-verification]
learning_outcomes:
  - Read and interpret email headers
  - Identify reply-to vs from discrepancies
  - Understand email forwarding chains
  - Analyze email threading patterns
sections:
  - id: header-inspection
    title: Email Header Deep Dive
    duration_minutes: 6
  - id: reply-to-vs-from
    title: Reply-To vs From Analysis
    duration_minutes: 5
  - id: forwarding-chains
    title: Understanding Forwarding Chains
    duration_minutes: 5
  - id: email-threading
    title: Email Threading & Conversation Analysis
    duration_minutes: 4
---

# Email Header Deep Dive

Email headers record the journey of a message. Reading them exposes spoofing, relay abuse, and anomalies hidden from the body.

### Key header fields

- **Received:** Each server adds a `Received` line. Read bottom-to-top to follow the path.
- **Return-Path:** Shows the bounce address—often hijacked during spoofing.
- **Authentication-Results:** Provides SPF, DKIM, and DMARC verdicts recorded by your mail gateway.
- **Message-ID:** Unique identifier. Legit domains use consistent formats (`<GUID@mail.company.com>`).

### Practical workflow

1. Open the email → “View Original” (Gmail) or “View Source” (Outlook).  
2. Verify the sending IP in the earliest `Received` header; compare against known IP ranges.  
3. Check `Authentication-Results` for failures or missing signatures.  
4. Validate `Message-ID`—random strings from free email services impersonating corporate domains are suspicious.

Document anomalies when reporting to security; headers are the forensic evidence they rely on.

# Reply-To vs From Analysis

Attackers often set a convincing `From` address but redirect replies elsewhere using `Reply-To`.

### Signs of tampering

- `From: CEO <ceo@company.com>`  
  `Reply-To: emergencyfinance@gmail.com`
- `From` domain matches your organization but `Reply-To` points to an external inbox.
- `Reply-To` uses lookalike domains (`finance-support@companv.com`).

### Defense tactics

- Hover over the sender name to expand details in your mail client; review both fields.
- Configure mail rules that flag or quarantine messages where `Reply-To` differs from `From` for internal senders.
- When in doubt, reply using a new message to the known official address instead of the provided `Reply-To`.

# Understanding Forwarding Chains

Phishing actors piggyback on real threads or forward chains to gain legitimacy.

### What to inspect

- **Original sender authenticity:** Validate the earliest message in the chain—is it genuine or fabricated?
- **Injected links:** Attackers often append a malicious link at the very top, counting on you to trust the previous conversation.
- **Formatting inconsistencies:** Look for mismatched fonts, missing signatures, or abrupt tone changes where the attacker joined.

### Defender tips

- Reply separately to the most recent legitimate sender (“Did you add this link?”).
- Check attachment history—if the forwarded thread suddenly includes a new file, validate with the source.
- Teach teams to report suspicious forwards even if most of the thread appears authentic.

# Email Threading & Conversation Analysis

Thread-aware phishing leverages real-time collaboration platforms and busy inboxes.

- **Hijacked conversations:** Attackers take over an inbox and continue existing deals or approvals.
- **Blind carbon copy (BCC) traps:** The attacker BCCs you so replies bypass the original participants, giving them direct engagement.
- **Time-zone manipulation:** Messages sent late at night create pressure for morning response without scrutiny.

### Analytical approach

1. Confirm participation: Were you part of this conversation before? If not, why were you added now?  
2. Review attachments and links added since the last legitimate message.  
3. Cross-check dates and times; unexpected gaps or timestamp jumps may indicate a hijack.  
4. Reach out to trusted participants via secondary channels to confirm authenticity.

Advanced email analysis blends technical header review with conversational context. Combine both to surface subtle compromises that automated filters might miss.
