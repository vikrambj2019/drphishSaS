---
id: credential-protection
title: Credential Harvesting Defense
description: Learn to recognize and avoid credential harvesting attacks
difficulty: beginner
estimated_time_minutes: 15
tags: [credentials, fake-login, password-manager, mfa, authentication]
prerequisites: [url-inspection]
learning_outcomes:
  - Recognize fake login pages and credential harvesting attempts
  - Understand password manager benefits for phishing protection
  - Learn multi-factor authentication (MFA) best practices
sections:
  - id: recognizing-fake-logins
    title: Recognizing Fake Login Pages
    duration_minutes: 5
  - id: password-managers
    title: Password Managers as Phishing Defense
    duration_minutes: 5
  - id: mfa-basics
    title: Multi-Factor Authentication Basics
    duration_minutes: 5
---

# Recognizing Fake Login Pages

**Learning Objective:** Spot visual and behavioral red flags before you type a single character into a website.

Phishing pages copy legitimate branding, but subtle tells give them away:

- **URL mismatch** — Hover over the address bar and confirm the domain exactly matches the real site (`login.company.com`, not `login-secure-company.com`).
- **Generic greeting** — Real login portals rarely greet you by name; fake ones nearly always use “Dear user” or no greeting.
- **Broken HTTPS indicators** — Missing lock icon, certificate warnings, or odd certificate issuers (e.g., “Let's Encrypt” for a high-value bank) are red flags.
- **Inconsistent design** — Pixelated logos, off-brand colors, or mismatched fonts suggest a cloned page.

### Side-by-side check

| Signal | Legitimate Portal | Fake Portal |
|--------|-------------------|-------------|
| URL | `https://portal.company.com/login` | `https://portal.company-support.com/login` |
| Login flow | Redirects through SSO with MFA | Goes straight to password form |
| Password reset | Links to corporate reset flow | Opens a form asking for old password |

### Quick “Before You Type” checklist

1. Read the full URL slowly.
2. Look for the lock icon and inspect the certificate (click the lock → certificate).
3. Confirm the page came from a trusted source (bookmark, official mobile app, or typed URL).  
4. Verify that the page is the expected step in your normal login journey (SSO redirect, company splash screen, etc.).

If anything feels off, stop. Use a known-good bookmark or contact IT rather than proceeding.

# Password Managers as Phishing Defense

Password managers (1Password, Bitwarden, Dashlane, etc.) do more than remember passwords—they enforce domain matching.

- **Autofill requires exact domain match.** If you saved credentials for `mail.company.com`, the manager will refuse to fill `mail-company.com`.
- **Generated unique passwords reduce blast radius.** Even if one credential leaks, attackers can’t reuse it elsewhere.
- **Password sharing stays controlled.** Shared vaults keep departmental logins in sync without email attachments or sticky notes.

### How to leverage this protection

1. Save every corporate login into the manager the first time you use it.
2. Enable browser extensions and mobile autofill so domain checking happens instantly.
3. Decline autofill requests if the manager warns “Domain mismatch” or “Unknown site”.
4. Report suspicious sites that triggered a mismatch to security—include the URL for analysis.

When you encounter a page where the manager has nothing to autofill, pause. Either you are on a new service, or the site is fraudulent. Confirm with your security team before proceeding.

# Multi-Factor Authentication Basics

MFA creates a second barrier even if a password leaks, but only if configured correctly.

## Common MFA factors

- **Something you have:** Authenticator apps (Microsoft Authenticator, Duo), FIDO2 keys (YubiKey), hardware tokens.
- **Something you are:** Biometrics (Touch ID, Windows Hello).
- **Something you receive:** SMS or email codes (use only as a fallback—attackers can intercept).

## Best practices for strong MFA

- Prefer **app-based push approvals** or **hardware keys**; avoid SMS or voice calls when alternatives exist.
- Enable **number matching** or **contextual prompts** (e.g., Microsoft Authenticator’s location map) to prevent MFA fatigue attacks.
- Never approve a push notification you didn’t initiate—treat unsolicited prompts as a sign your password is compromised.
- Register at least two factors (primary plus backup) to avoid lockouts if a device is lost.

## If you fall for a fake page

1. Immediately change your password from a trusted device.
2. Revoke active sessions and reset MFA devices where possible.
3. Notify the security team with the suspicious URL and any details you captured.

Combining vigilant URL inspection, a password manager, and resilient MFA drastically reduces the impact of credential phishing—even when an email slips past filters.
