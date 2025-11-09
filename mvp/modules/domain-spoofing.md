---
id: domain-spoofing
title: Advanced Domain Spoofing Techniques
description: Homograph attacks, IDN abuse, and sophisticated domain tricks
difficulty: advanced
estimated_time_minutes: 15
tags: [domain, homograph, idn, punycode, unicode, spoofing]
prerequisites: [url-inspection, typosquatting]
learning_outcomes:
  - Recognize homograph attacks (unicode lookalikes)
  - Understand IDN (Internationalized Domain Names) abuse
  - Identify subdomain manipulation tricks
  - Decode punycode domains
sections:
  - id: homograph-attacks
    title: Homograph Attacks (Unicode Lookalikes)
    duration_minutes: 5
  - id: idn-attacks
    title: IDN Abuse & Internationalized Domains
    duration_minutes: 4
  - id: subdomain-tricks
    title: Advanced Subdomain Manipulation
    duration_minutes: 3
  - id: punycode
    title: Understanding Punycode
    duration_minutes: 3
---

# Homograph Attacks (Unicode Lookalikes)

Homograph attacks swap characters with visually similar Unicode glyphs to fool the eye.

### Common swaps

- Latin “a” → Cyrillic “а” (same look, different code point)
- Latin “o” → Greek “ο”
- Latin “rn” → looks like “m”

**Example:** `secure.apple.com` vs `secure.аррӏе.com` (Cyrillic characters highlighted). To humans they look identical; browsers may display the imposter without warning.

### Detection tactics

- Copy/paste the domain into a plain-text editor—look for unexpected characters or spacing.
- Switch the browser’s address bar to show punycode by copying the URL and pasting elsewhere; suspicious domains start with `xn--`.
- Maintain an allowlist of approved domains for critical applications; anything outside the list triggers verification.

# IDN Abuse & Internationalized Domains

Internationalized Domain Names (IDN) allow non-ASCII characters (Chinese, Cyrillic, etc.). Attackers register legitimate-looking names in foreign scripts to impersonate global brands.

### Risk scenarios

- Multinational teams receiving emails from regional partners.
- Supply chain vendors operating across multiple languages.
- Global login portals (`sso.company.com`) targeted with localized lookalikes.

### Defense

- Configure browsers and email clients to always display punycode for mixed-script domains.
- Train employees that invoices or login prompts from unexpected country-code top-level domains (`.ru`, `.cn`, `.tk`) should be verified before action.
- Use DNS filtering solutions that block newly registered domains and suspicious IDNs.

# Advanced Subdomain Manipulation

Attackers register domains that include trusted names as subdomains, hoping recipients only read the left-most part.

**Example:** `microsoft.account-security-update.com` is owned by whoever registered `account-security-update.com`, not Microsoft.

### Spotting tricks

- Read domains right-to-left: the root domain is the last two labels (`update.com` in the example above).
- Look for excessive nesting (`login.portal.hr.company.com.attacker.net`)—legit services rarely exceed three labels.
- Beware of hyphenated or concatenated words mimicking single domains (`okta-login.com` vs `okta.com`).

### Control measures

- Bookmark official login URLs and distribute them via the corporate intranet.
- Use secure email gateways to flag or rewrite URLs pointing to unknown domains.
- For critical workflows, implement SSO with conditional access—users authenticate via trusted identity providers, not ad-hoc links.

# Understanding Punycode

Browsers encode Unicode domains using punycode to ensure compatibility. Punycode strings start with `xn--`.

### Why it matters

- Attackers can register `xn--paypl-l2d.com`, which displays as `payрal.com` (note the Cyrillic “р”).
- Some security tools log domains in punycode; analysts must convert to visualize the impersonation.

### Verification steps

1. When you see `xn--` domains in logs or emails, decode them using built-in browser tools or command-line utilities (`idn2`, `python -m idna`).
2. Compare the decoded output against your allowlist of legitimate domains.
3. Escalate any suspicious punycode findings to security; block them at DNS, firewall, and endpoint levels.

Advanced attackers mix homograph, IDN, and subdomain tricks. Combine technical controls (domain allowlists, DNS filtering) with user awareness to keep domain spoofing from breaching your defenses.
