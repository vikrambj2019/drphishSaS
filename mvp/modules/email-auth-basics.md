---
id: email-auth-basics
title: Email Authentication Basics
description: Understand how email authentication works and how to verify sender legitimacy
difficulty: beginner
estimated_time_minutes: 12
tags: [spf, dkim, dmarc, email-headers, sender-verification, spoofing]
prerequisites: []
learning_outcomes:
  - Understand how SPF, DKIM, and DMARC protect against email spoofing
  - Learn to verify sender authenticity using email headers
  - Identify common sender spoofing techniques
  - Recognize reply-to address mismatches
sections:
  - id: spf-dkim-dmarc
    title: SPF, DKIM, and DMARC Overview
    duration_minutes: 4
  - id: sender-verification
    title: Verifying Email Senders
    duration_minutes: 4
  - id: reply-to-tricks
    title: Reply-To Address Tricks
    duration_minutes: 4
---

# SPF, DKIM, and DMARC Overview

**Learning Objective:** Understand the three main email authentication technologies that help prevent sender spoofing and how they protect you.

## The Problem: Email Spoofing

Email was designed in the 1970s without strong security. **Anyone can claim to be anyone** when sending email.

**Example of the problem:**
```
From: ceo@yourcompany.com
Subject: Urgent Wire Transfer

Hi Finance Team,
Please wire $50,000 to...
```

**The scary truth:** This email might NOT actually be from your CEO! Attackers can fake the "From" address.

## How Email Authentication Helps

Three technologies work together to verify that emails are actually from who they claim to be:

1. **SPF** (Sender Policy Framework) - "Is this server allowed to send for this domain?"
2. **DKIM** (DomainKeys Identified Mail) - "Is this email's content authentic and unmodified?"
3. **DMARC** (Domain-based Message Authentication) - "What should I do if SPF or DKIM fails?"

Think of them as three security checkpoints at an airport.

---

## SPF: Sender Policy Framework

**What it does:** Verifies that the email server is authorized to send email for a domain.

### How SPF Works

1. **Your company publishes a list** of authorized email servers in DNS
2. **When you receive an email** claiming to be from `@yourcompany.com`
3. **The receiving server checks:** "Is the sending server on the approved list?"
4. **If YES** → SPF PASS ✅
5. **If NO** → SPF FAIL ❌

### Real-World Example

**Scenario:** You receive an email claiming to be from `support@paypal.com`

1. **Your email server looks up** PayPal's SPF record
2. **PayPal's SPF record says:** "Only servers at 1.2.3.4 and 5.6.7.8 can send for us"
3. **The email came from:** Server 99.99.99.99 (NOT on the list!)
4. **Result:** SPF FAIL ❌ → This is likely phishing!

### SPF Limitations

- ⚠️ **Doesn't check the "From" address** - Only checks the server
- ⚠️ **Breaks when forwarding** - Forwarded emails fail SPF
- ⚠️ **Doesn't verify content** - Email could still be modified

**That's why we also need DKIM and DMARC!**

---

## DKIM: DomainKeys Identified Mail

**What it does:** Adds a digital signature to verify the email hasn't been tampered with and confirms the sending domain.

### How DKIM Works

1. **Sending server signs the email** with a private cryptographic key
2. **The signature is added** to the email headers (invisible to users)
3. **Receiving server looks up** the public key in DNS
4. **Verifies the signature** using the public key
5. **If signature matches** → DKIM PASS ✅
6. **If signature doesn't match or is missing** → DKIM FAIL ❌

### What DKIM Protects Against

✅ **Content modification** - If someone changes the email in transit, signature breaks
✅ **Domain verification** - Confirms the domain actually sent this email
✅ **Replay attacks** - Signatures include timestamps

### DKIM Analogy

Think of DKIM like a **tamper-evident seal** on a package:
- If the seal is intact → package wasn't opened
- If the seal is broken → someone tampered with it

### Real-World Example

**Legitimate Email from Bank:**
```
From: alerts@bankofamerica.com
DKIM-Signature: v=1; a=rsa-sha256; d=bankofamerica.com; s=selector1;
  h=from:to:subject:date;
  bh=abc123...;
  b=xyz789...
```

Your email server:
1. Looks up `selector1._domainkey.bankofamerica.com`
2. Gets Bank of America's public key
3. Verifies the signature matches
4. **Result:** ✅ DKIM PASS - Email is authentic!

**Phishing Email pretending to be Bank:**
```
From: alerts@bankofamerica.com
(No DKIM signature, or signature from different domain)
```

**Result:** ❌ DKIM FAIL or MISSING - This is phishing!

---

## DMARC: Domain-based Message Authentication

**What it does:** Tells receiving servers what to do when SPF or DKIM fails, and provides reporting.

### How DMARC Works

DMARC is the **policy enforcement layer** that uses SPF and DKIM results.

1. **Domain owner publishes policy:** "If SPF and DKIM both fail, REJECT the email"
2. **Receiving server checks** SPF and DKIM
3. **If both fail,** follows the DMARC policy
4. **Possible actions:**
   - `none` - Do nothing, just report (monitoring mode)
   - `quarantine` - Send to spam folder
   - `reject` - Block the email entirely

### DMARC Policies in the Wild

| Company | DMARC Policy | What it means |
|---------|-------------|---------------|
| PayPal | `reject` | Any failed authentication = blocked email |
| IRS | `reject` | Zero tolerance for spoofing |
| Small Business Inc. | `none` | Just monitoring, doesn't block |

### Why DMARC Matters to You

When a company has a strong DMARC policy (`reject`):
- **You're protected** - Spoofed emails get blocked before reaching you
- **High confidence** - If you receive an email, it's likely legitimate

When a company has weak/no DMARC:
- **You're vulnerable** - Spoofed emails can reach your inbox
- **Extra vigilance needed** - Must verify emails manually

### How to Check DMARC Status

You can't easily check DMARC as an end user, but you can look for these signs:

🔴 **Warning sign:** Email from well-known company but lacks authentication
🟢 **Good sign:** Your email client shows "Verified sender" badge
🟢 **Good sign:** Email passes through without spam warnings

---

## How They Work Together

SPF + DKIM + DMARC create a **three-layer defense**:

```
┌─────────────────────────────────────────┐
│  Incoming Email Claims:                 │
│  From: ceo@company.com                  │
└──────────────┬──────────────────────────┘
               │
               ▼
    ┌──────────────────────┐
    │   SPF Check          │  ← Is the sending server authorized?
    │   ✅ PASS or ❌ FAIL │
    └──────────┬───────────┘
               │
               ▼
    ┌──────────────────────┐
    │   DKIM Check         │  ← Is the signature valid?
    │   ✅ PASS or ❌ FAIL │
    └──────────┬───────────┘
               │
               ▼
    ┌──────────────────────┐
    │   DMARC Policy       │  ← What should we do with the results?
    │   - Both PASS → ✅   │
    │   - One PASS → ⚠️    │
    │   - Both FAIL → ❌   │
    └──────────────────────┘
```

**Best case:** Both SPF and DKIM pass → High confidence email is legitimate
**Warning:** One passes, one fails → Requires investigation
**Danger:** Both fail → Likely phishing/spoofing

---

## Key Takeaways

1. **SPF** verifies the sending server is authorized
2. **DKIM** verifies the email hasn't been tampered with
3. **DMARC** enforces policy when authentication fails
4. **All three together** provide strong protection against spoofing
5. **Companies with strict DMARC** (reject) = better protection for you
6. **Authentication helps** but isn't perfect - still verify suspicious emails

---

# Verifying Email Senders

**Learning Objective:** Learn practical techniques to verify whether an email is actually from who it claims to be, even without technical knowledge.

## The "From" Field Can Lie

The email "From" address you see can be **easily faked**:

```
What you see:
From: Tim Cook <tim.cook@apple.com>

What's actually happening:
Real sender: scammer@fakeemail.xyz
Display name: "Tim Cook <tim.cook@apple.com>"
```

**YOU CANNOT TRUST THE FROM ADDRESS ALONE!**

## How to Verify Senders

### Method 1: Check the Actual Email Address

Don't just read the display name. Click on or hover over the sender to see the FULL address.

**Example:**

**Display:** `HR Department`
**Actual:** `payroll-updates@hr-notices-2024.xyz` ← 🚨 FAKE!

**Display:** `CEO John Smith`
**Actual:** `jsmith@yourcompany.com` ← ✅ Could be legitimate

**Red flags in email addresses:**
- Free email providers (`gmail.com`, `yahoo.com`, `outlook.com`) for business communication
- Misspelled company domains (`@microsft.com` instead of `@microsoft.com`)
- Strange domains (`@secure-company-portal.xyz`)
- Numbers added to company names (`@company2024.com`)
- Generic addresses for specific people (`generic123@domain.com` claiming to be the CEO)

### Method 2: Look for Authentication Indicators

Modern email clients show authentication status:

**Gmail:**
- Shows sender's profile picture (if verified)
- "This message seems dangerous" warning for failed auth
- Question mark icon for unverified senders

**Outlook:**
- Blue checkmark for verified senders
- "External" tag for emails from outside your organization
- "Caution: This sender failed authentication" warnings

**Apple Mail:**
- "This message may not be from..." warning
- Shows authentication failures in headers

### Method 3: Examine the Email Header

**Email headers** contain the authentication results (for advanced users).

**How to view headers:**

- **Gmail:** Open email → Three dots (⋮) → "Show original"
- **Outlook:** Open email → File → Properties → Internet headers
- **Apple Mail:** View → Message → All Headers

**What to look for:**
```
Authentication-Results: spf=pass dkim=pass dmarc=pass
```

✅ **Good:** All three pass
⚠️ **Suspicious:** One or more fail
🚨 **Danger:** All fail or "none"

### Method 4: Verify Through Alternative Channel

**The gold standard:** Confirm through a DIFFERENT communication method.

**Examples:**

📧 **Email claims:** "CEO needs you to wire $50,000 immediately"
📞 **You do:** Call the CEO's known phone number to confirm

📧 **Email claims:** "IT requires password reset at this link"
🚶 **You do:** Walk to IT department and ask in person

📧 **Email claims:** "Vendor changed bank account for payments"
📧 **You do:** Email the vendor at their KNOWN address (not reply) to confirm

**Why this works:** Attackers control ONE channel (email), not multiple channels.

## Common Sender Spoofing Techniques

### Technique 1: Display Name Spoofing

**What you see:** `CFO Sarah Johnson <sjohnson@company.com>`
**Reality:** Actual address is `scammer@fakeemail.com`
**How:** Attackers set display name to look like a real person

**Defense:** Always check the actual email address, not just the display name!

### Technique 2: Lookalike Domains

**Real domain:** `@microsoft.com`
**Fake domains:**
- `@micros0ft.com` (zero instead of o)
- `@microsoft-support.com` (extra words)
- `@microsoftt.com` (extra t)

**Defense:** Read email addresses character by character slowly!

### Technique 3: Compromised Accounts

Sometimes attackers hack a **real** account:

**Real account:** `john@vendor-company.com` (legitimate!)
**But:** John's account was hacked, so the email is malicious

**Defense:**
- Look for unusual language or requests
- Verify unexpected requests through alternative channels
- Check if the email seems "off" even if from a known address

### Technique 4: Subdomain Abuse

**Real company:** `company.com`
**Attacker registers:** `company.com.fake-site.net`

**Display in email:** `alerts@company.com.fake-site.net`
**Looks like:** "company.com" at first glance

**Defense:** Read the FULL domain from right to left! (Remember: `.net` is the real domain here, not `.com`)

## Red Flags for Sender Verification

Check for these warning signs:

- [ ] Email from "CEO" or "Executive" using free email provider (Gmail, Yahoo)
- [ ] Display name doesn't match email address
- [ ] First-time sender requesting sensitive actions (wire transfer, password reset)
- [ ] Email from colleague but using unexpected address
- [ ] "External" tag in Outlook when it claims to be internal
- [ ] Authentication warnings in email client
- [ ] Sender address is a slight misspelling of a known domain
- [ ] Generic address (info@, admin@) for what should be a specific person

## Quick Verification Checklist

Before trusting an email sender:

1. ✅ **Check actual email address** (not just display name)
2. ✅ **Look for authentication indicators** (badges, warnings)
3. ✅ **Compare to previous emails** from this person/company
4. ✅ **Verify unexpected requests** through alternative channels
5. ✅ **Trust your instincts** - Does something feel "off"?

## Key Takeaways

1. **Display names can be faked** - Always check the actual email address
2. **Use alternative channels** to verify unexpected or sensitive requests
3. **Email authentication helps** but isn't foolproof
4. **When in doubt, verify manually** - A 2-minute call can prevent a $50,000 loss
5. **Even legitimate addresses can be compromised** - Verify unusual requests regardless

---

# Reply-To Address Tricks

**Learning Objective:** Understand how attackers use reply-to address mismatches to trick victims and how to spot this tactic.

## What is a Reply-To Address?

Every email has TWO sender addresses:

1. **From:** Who the email claims to be from (what you see)
2. **Reply-To:** Where replies will actually go (usually hidden)

Normally these match:
```
From: john@company.com
Reply-To: john@company.com
```

But attackers can set them differently:
```
From: cfo@yourcompany.com (FAKE display)
Reply-To: scammer@attackermail.com (Where replies ACTUALLY go)
```

## How the Attack Works

### Step 1: Attacker Sends Fake Email

```
From: CEO Sarah Johnson <sjohnson@yourcompany.com>
Reply-To: sarah.johnson.ceo@temporarymail.com

Subject: Urgent Acquisition - Confidential

Hi Team,
We're acquiring a company. I need you to handle the wire transfer.
Please reply immediately for bank details.

Thanks,
Sarah
```

### Step 2: Victim Hits "Reply"

The victim clicks "Reply" thinking they're responding to their CEO.

**Their reply actually goes to:** `sarah.johnson.ceo@temporarymail.com` (ATTACKER!)

### Step 3: Attacker Responds with Instructions

```
From: sarah.johnson.ceo@temporarymail.com
To: victim@yourcompany.com

Great, here are the wire transfer details:
Bank: XYZ International Bank
Account: 12345678
Amount: $250,000

Please process today. Thanks!
```

### Step 4: Victim Sends Money to Attacker

The victim thinks they've been communicating with their CEO the whole time, but it's been the attacker!

## Why This Attack is Effective

1. **Hidden from view** - Most email clients don't prominently show Reply-To address
2. **Feels interactive** - Victim has a "conversation" with the "CEO"
3. **Bypasses verification** - Victim thinks "I'm replying to the CEO's email, so it's safe"
4. **Builds trust** - Multiple exchanges make it seem more legitimate

## How to Spot Reply-To Mismatches

### Method 1: Check Reply-To Before Responding

**In Gmail:**
1. Click the down arrow (▼) next to the sender's name
2. Look at both "From" and "Reply-to"
3. **If they're different** → 🚨 RED FLAG!

**In Outlook:**
1. Open the email
2. Go to File → Properties
3. Check "Reply-To" field
4. **If it differs from "From"** → 🚨 RED FLAG!

**In Apple Mail:**
1. View → Message → All Headers
2. Look for "Reply-To:" line
3. **If present and different** from "From:" → 🚨 RED FLAG!

### Method 2: Watch for Address Changes

When you hit reply, **look at the "To:" field**:

**Normal (safe):**
```
To: john@company.com (same as From)
```

**Suspicious:**
```
To: john.smith.temp@gmail.com (different from From!)
```

**If the address changes, STOP!** Investigate before replying.

### Method 3: Look for Free Email Providers

**Red flag:** Executive or official communication with Reply-To using:
- @gmail.com
- @yahoo.com
- @outlook.com
- @protonmail.com
- @tutanota.com (often used for scams)
- @guerrillamail.com (temporary email)

**Legitimate businesses don't use free email for official communication!**

## Real-World Examples

### Example 1: CEO Fraud / BEC Attack

```
From: CEO Michael Chen <mchen@techcorp.com>
Reply-To: michael.chen.ceo@protonmail.com

Subject: URGENT: Acquisition Wire Transfer

Team,
We're acquiring a startup. I need Finance to wire funds TODAY.
Reply for details. This is time-sensitive and confidential.

- Michael
```

**Red flags:**
- ❌ Reply-To uses ProtonMail (free email)
- ❌ Reply-To doesn't match From address
- ❌ Urgency + secrecy
- ❌ Financial request via email

### Example 2: Vendor Payment Redirect

```
From: accounts@vendor-company.com
Reply-To: accounts.payable.2024@gmail.com

Subject: Updated Payment Information

Dear Client,
Our bank details have changed. Please update your records
and send future payments to the new account.

Reply to confirm receipt.
```

**Red flags:**
- ❌ Reply-To uses Gmail
- ❌ Unexpected payment detail changes
- ❌ Reply-To doesn't match vendor's domain

### Example 3: HR Impersonation

```
From: HR Department <hr@yourcompany.com>
Reply-To: hr.payroll.update@outlook.com

Subject: W-4 Tax Form Update Required

Employee,
IRS requires updated W-4 forms. Reply with SSN and DOB
to receive your updated form.

Thank you,
HR Team
```

**Red flags:**
- ❌ Reply-To uses Outlook.com (free email)
- ❌ Asking for sensitive info (SSN) via email
- ❌ HR should use internal systems, not email

## Legitimate Uses of Reply-To

**Not all Reply-To mismatches are malicious!** Some legitimate uses:

✅ **Mailing lists** - From: list@company.com, Reply-To: discussion@company.com
✅ **Support tickets** - From: noreply@vendor.com, Reply-To: support@vendor.com
✅ **Marketing campaigns** - From: newsletter@company.com, Reply-To: marketing@company.com

**Key difference:** Legitimate uses still use the SAME company domain!

**Suspicious:** Company domain → Free email provider
**Legitimate:** Company domain A → Company domain B (same company)

## How to Safely Handle Reply-To Mismatches

If you notice a mismatch:

1. **DON'T reply** to the email
2. **Verify** through an alternative channel:
   - Call the person's known phone number
   - Email their KNOWN address (from your contacts, not from the suspicious email)
   - Use internal chat system (Slack, Teams)
3. **Report** to IT security immediately
4. **If legitimate,** the person will understand your caution

## Protective Measures

### For Individuals:
1. **Always check Reply-To** before responding to sensitive requests
2. **Use company communication tools** (Slack, Teams) for internal communication
3. **Verify financial requests** through phone calls
4. **Train yourself** to spot address mismatches

### For IT Departments:
1. **Email gateway warnings** - Flag Reply-To mismatches
2. **External email tags** - Mark emails from outside organization
3. **DMARC policies** - Prevent domain spoofing
4. **User training** - Regular phishing simulation

## Key Takeaways

1. **Reply-To can differ from From** - Attackers exploit this
2. **Check where replies actually go** before responding
3. **Free email as Reply-To is suspicious** for business communication
4. **Verify unexpected requests** through alternative channels
5. **When in doubt, don't reply** - Use a known contact method instead

---

## Final Module Summary

You've completed **Email Authentication Basics**! You now know:

✅ How SPF, DKIM, and DMARC work together to prevent spoofing
✅ How to verify email senders using multiple techniques
✅ How to spot Reply-To address mismatches and protect yourself

**Next Steps:**
- Check the Reply-To address on your next 10 emails
- View email headers for important emails to see authentication results
- Set up alternative verification channels for financial/sensitive requests

**Remember:** Email authentication helps, but always verify sensitive or unexpected requests through a different communication channel!

---

**Time to complete:** ~12 minutes
**Difficulty:** Beginner
**Key skill:** Sender verification and email authentication
