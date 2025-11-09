---
id: url-inspection
title: URL Inspection & Link Safety
description: Learn to identify suspicious URLs and safely inspect links before clicking
difficulty: beginner
estimated_time_minutes: 10
tags: [url, link, domain, phishing, typosquatting]
prerequisites: []
learning_outcomes:
  - Identify suspicious domain names and common spoofing techniques
  - Safely hover over links to preview destinations
  - Recognize URL shorteners and when they pose risks
  - Spot typosquatting and lookalike domains
sections:
  - id: spotting-domains
    title: Spotting Suspicious Domains
    duration_minutes: 3
  - id: hovering-links
    title: Hovering Links Safely
    duration_minutes: 3
  - id: url-shorteners
    title: Understanding URL Shorteners
    duration_minutes: 2
  - id: typosquatting
    title: Recognizing Typosquatting Attacks
    duration_minutes: 2
---

# Spotting Suspicious Domains

**Learning Objective:** By the end of this section, you'll be able to quickly identify suspicious domain names in emails and distinguish them from legitimate company URLs.

## What is a Domain Name?

A domain is the core part of a web address. For example, in `https://www.paypal.com/login`, the domain is `paypal.com`.

**Anatomy of a URL:**
```
https://www.paypal.com/login?session=abc123
  |      |     |      |         |
  |      |     |      |         └─ Query parameters (can be anything)
  |      |     |      └─────────── Path (can be anything)
  |      |     └────────────────── Domain (THIS IS CRITICAL)
  |      └──────────────────────── Subdomain (can be misleading!)
  └─────────────────────────────── Protocol (https = secure)
```

## Common Domain Tricks Attackers Use

### 1. Extra Characters or Words
Attackers add extra words to make domains look official:

❌ **FAKE:** `paypal-secure.com` (not PayPal!)
❌ **FAKE:** `paypal.verification-required.com` (not PayPal!)
❌ **FAKE:** `secure-paypal.com` (not PayPal!)
✅ **REAL:** `paypal.com` (official domain)

**Rule:** The domain ends at the LAST part before `.com` (or `.org`, `.net`, etc.). Everything before that is just a subdomain attackers can create.

### 2. Misspellings
Subtle misspellings that look correct at a glance:

❌ `paypa1.com` (number 1 instead of letter l)
❌ `paypai.com` (i instead of l)
❌ `arnaz0n.com` (zero instead of o)
❌ `micros0ft.com` (zero instead of o)
✅ `paypal.com`, `amazon.com`, `microsoft.com` (correct)

### 3. Wrong Top-Level Domain (TLD)
Legitimate companies typically use `.com`, but attackers use alternatives:

❌ `paypal.net` (PayPal doesn't use .net)
❌ `microsoft.co` (missing the 'm')
❌ `amazon.online` (suspicious TLD)
✅ `paypal.com`, `microsoft.com`, `amazon.com`

### 4. Subdomain Deception
**CRITICAL:** Read the domain from RIGHT to LEFT!

❌ **FAKE:** `paypal.com.security-check.net`
   - Real domain: `security-check.net` (NOT PayPal!)
   - `paypal.com` is just a subdomain here

❌ **FAKE:** `microsoft.com.account-verify.online`
   - Real domain: `account-verify.online` (NOT Microsoft!)

✅ **REAL:** `login.paypal.com`
   - Real domain: `paypal.com` (correct!)
   - `login` is just a subdomain PayPal controls

## Red Flags Checklist

When checking a domain, look for:

- [ ] Extra words or hyphens (`paypal-secure.com`, `account-microsoft.com`)
- [ ] Misspelled company names (`arnazon.com`, `gooogle.com`)
- [ ] Numbers replacing letters (`paypa1.com`, `micros0ft.com`)
- [ ] Unusual top-level domains (`.online`, `.tk`, `.xyz` for known companies)
- [ ] Long, complex domains trying to look official
- [ ] Subdomains that mimic real companies (`paypal.com.fake-site.net`)

## Real-World Examples

### Example 1: Fake Bank Email
**Email says:** "Click here to verify your Bank of America account"
**Link shows:** `https://www.bankofamerica.com.verify-account.secure-login.net/update`

**Analysis:**
- The REAL domain is: `secure-login.net` (NOT Bank of America!)
- `bankofamerica.com` is just a subdomain to trick you
- **Verdict:** 🚨 PHISHING

### Example 2: Fake Shipping Notification
**Email says:** "Your UPS package is ready for pickup"
**Link shows:** `https://ups-tracking.com/package/12345`

**Analysis:**
- The real UPS domain is: `ups.com`
- This is: `ups-tracking.com` (different domain!)
- **Verdict:** 🚨 PHISHING

### Example 3: Legitimate Microsoft Link
**Email says:** "Sign in to view your OneDrive files"
**Link shows:** `https://onedrive.live.com/view?id=abc123`

**Analysis:**
- Domain is: `live.com` (Microsoft's domain for cloud services)
- `onedrive` is a subdomain Microsoft controls
- Uses `https://` (secure)
- **Verdict:** ✅ LIKELY LEGITIMATE (but still verify sender!)

## Key Takeaways

1. **The domain is KING** - Focus on the actual domain, not subdomains or paths
2. **Read right to left** - Find the `.com` (or `.org`, etc.) and check what's directly before it
3. **When in doubt, don't click** - Type the company's URL directly in your browser
4. **Legitimate companies use consistent domains** - PayPal always uses `paypal.com`, not variations

---

# Hovering Links Safely

**Learning Objective:** Master the technique of previewing link destinations before clicking, and understand when to avoid clicking altogether.

## The Hover Technique

**Never click a link blindly.** Always hover your mouse over it first to see where it really goes.

### How to Hover (Desktop)

1. **Move your mouse** over the link (DON'T CLICK!)
2. **Look at the bottom-left** of your browser/email client
3. **Read the full URL** that appears
4. **Verify the domain** matches what you expect

**Example:**
```
Email text: "Click here to reset your password"
Hover reveals: https://paypa1.com/reset
                       ^^^^^^^ - FAKE! (number 1 instead of L)
```

### How to Check Links on Mobile

On smartphones, hovering doesn't work. Instead:

1. **Press and hold** the link (don't tap!)
2. A menu will appear showing the **full URL**
3. **Read the URL carefully** before choosing to open
4. Or **cancel** if it looks suspicious

**Better option on mobile:** Don't click links in emails. Instead, open the company's app or type their website in your browser directly.

## What to Look For When Hovering

### 1. Does the Display Text Match the Actual Link?

Attackers often disguise links:

**Display:** "Click here: www.paypal.com"
**Actual link:** `https://paypa1.com/login` (FAKE!)

**Display:** "Go to: microsoft.com"
**Actual link:** `https://microsoft.account-verify.xyz` (FAKE!)

### 2. Is the Link Absurdly Long?

Suspicious URLs are often very long to hide the real domain:

❌ `https://account.microsoft.com.verify.security.login-required.update-password.confirm-identity.suspicious-activity.click-here-now.xyz/login?redirect=...`

Legitimate companies use clean, short URLs:

✅ `https://account.microsoft.com/login`

### 3. Does It Match the Email Context?

**Example:** Email claims to be from "HR Department - Payroll Update"
**But link goes to:** `dropbox.com/shared/abc123`

❓ **Question:** Why would HR use Dropbox for payroll? This is suspicious!

### 4. Does It Use HTTP Instead of HTTPS?

❌ `http://paypal.com/login` (NO lock icon, unencrypted)
✅ `https://paypal.com/login` (Lock icon, encrypted)

**Note:** HTTPS alone doesn't mean safe! Attackers can also use HTTPS. It just means the connection is encrypted, not that the site is legitimate.

## When to NEVER Click

Even with hovering, sometimes you should avoid clicking entirely:

🚫 **Unsolicited password reset links** - You didn't request it? Don't click it.
🚫 **"Urgent action required" within 24 hours** - Pressure tactics = red flag
🚫 **Prize or lottery winnings you didn't enter** - Classic scam
🚫 **Links from unknown senders** - No matter how official it looks
🚫 **Shortened URLs from suspicious sources** - Can't verify destination

## Safe Alternative: Manual Navigation

Instead of clicking links in emails:

1. **Open a new browser tab**
2. **Type the company's URL** directly (e.g., `paypal.com`)
3. **Log in normally**
4. **Check your account** for any legitimate notifications

**This eliminates all risk from email links!**

## Key Takeaways

1. **Always hover before clicking** - See where links really go
2. **Display text can lie** - The actual URL is what matters
3. **When in doubt, navigate manually** - Type URLs yourself
4. **Mobile users: long-press** to preview links before opening
5. **Legitimate companies don't mind** if you navigate to them directly instead of clicking email links

---

# Understanding URL Shorteners

**Learning Objective:** Recognize when shortened URLs are safe vs. risky, and learn how to preview shortened links before clicking.

## What Are URL Shorteners?

URL shorteners like `bit.ly`, `tinyurl.com`, `goo.gl` turn long URLs into short ones:

**Long:** `https://www.example.com/blog/2024/november/top-10-security-tips-for-employees`
**Short:** `https://bit.ly/3xK9mPq`

## Why They're Used Legitimately

- **Social media character limits** (Twitter, SMS)
- **Cleaner appearance** in printed materials
- **Tracking clicks** for marketing campaigns
- **Tidying up long URLs** in presentations

## Why They're Risky

The problem: **You can't see where they go until you click!**

A shortened URL could lead to:
- ✅ A legitimate company blog post
- ❌ A phishing page designed to steal credentials
- ❌ A malware download site
- ❌ An adult or offensive website

**You can't tell by looking at:** `https://bit.ly/abc123`

## Red Flags for Shortened URLs

❌ **Unsolicited emails with shortened links** - Why hide the destination?
❌ **"Urgent" or "Limited time" messages** using shorteners
❌ **Financial or sensitive actions** requiring shortened links
❌ **Unknown senders** using URL shorteners
❌ **Official company emails** that should use their own domain

## Safe Ways to Handle Shortened URLs

### Option 1: Preview Before Clicking

Many URL expander tools let you see the destination first:

**Services:**
- `checkshorturl.com`
- `urlex.org`
- `getlinkinfo.com`

**How:**
1. Copy the shortened URL (DON'T click it!)
2. Paste into a URL expander service
3. Read the full destination
4. Decide if it's safe

### Option 2: Use Browser Extensions

Extensions like **Link Previewer** or **URL Expander** automatically show destinations when you hover over shortened links.

### Option 3: Look for the "+" Trick

Some shorteners let you add `+` to preview:

- `https://bit.ly/abc123` → `https://bit.ly/abc123+`
- This shows a preview page instead of redirecting

(Works for bit.ly, not all shorteners)

### Option 4: Don't Click - Ask for the Full URL

**Professional approach:**
> "For security, I don't click shortened URLs. Can you send me the full link?"

Legitimate senders will understand and comply.

## When Shortened URLs Are Acceptable

✅ **Personal messages from known contacts** sharing articles
✅ **Company's official social media** posts (verify it's the real account)
✅ **QR codes** you generated yourself
✅ **Printed materials** from trusted sources (after verification)

## Key Takeaways

1. **Shortened URLs hide destinations** - That's a security risk
2. **Preview before clicking** - Use URL expander services
3. **Beware of urgency + shorteners** - Classic phishing combo
4. **Legitimate companies usually don't need shorteners** in emails
5. **It's okay to ask for full URLs** - Security-conscious companies will appreciate it

---

# Recognizing Typosquatting Attacks

**Learning Objective:** Identify typosquatting techniques where attackers register domains with deliberate misspellings to trick users.

## What is Typosquatting?

**Typosquatting** (also called "URL hijacking") is when attackers register domain names that are tiny misspellings of popular websites.

**Example:**
- Real: `facebook.com`
- Typosquat: `faceb00k.com` (zeros instead of O's)
- Typosquat: `facebok.com` (missing 'o')
- Typosquat: `facebookk.com` (extra 'k')

## Why It Works

1. **Typing errors** - People accidentally type the wrong URL
2. **Visual similarity** - Glancing quickly, they look identical
3. **User trust** - "I typed it myself, so it must be safe"
4. **Mobile keyboards** - Easier to make mistakes on small screens

## Common Typosquatting Techniques

### 1. Character Substitution

Replace letters with similar-looking characters:

| Real | Typosquat | Trick |
|------|-----------|-------|
| `paypal.com` | `paypa1.com` | L → 1 (one) |
| `amazon.com` | `arnazon.com` | M → RN (looks like m) |
| `google.com` | `g00gle.com` | O → 0 (zero) |
| `microsoft.com` | `rnicrosoft.com` | M → RN |

### 2. Missing Characters

Drop a single letter:

- `facebook.com` → `facebok.com`
- `linkedin.com` → `linkedn.com`
- `instagram.com` → `instagam.com`

### 3. Added Characters

Add an extra letter:

- `twitter.com` → `twitterr.com`
- `apple.com` → `appple.com`
- `reddit.com` → `redddit.com`

### 4. Swapped Characters

Transpose adjacent letters:

- `google.com` → `gooogle.com`
- `paypal.com` → `paypla.com`
- `amazon.com` → `amaozn.com`

### 5. Different TLD (Top-Level Domain)

Use a different extension:

- `paypal.com` → `paypal.net` (PayPal doesn't use .net)
- `microsoft.com` → `microsoft.co` (missing 'm')
- `apple.com` → `apple.org` (Apple doesn't use .org for login)

## Real-World Typosquatting Examples

### Example 1: Google Typosquat
In 2006, `goggle.com` (missing one 'o') was a typosquat site that redirected to ads and potentially malicious content. Google eventually bought the domain.

### Example 2: PayPal Attacks
Common typosquats: `paypa1.com`, `paypai.com`, `paypal1.com`
These have been used to steal credit card information.

### Example 3: Banking Phishing
Attackers register: `wellsfargo1.com`, `wel1sfargo.com`, `wellsfrago.com`
Victims type the bank name quickly and end up on a fake login page.

## How to Protect Yourself

### 1. Use Bookmarks

**Best practice:** Bookmark important sites and always use the bookmark instead of typing.

- ✅ Bookmark your bank, email, social media
- ✅ Use the bookmark toolbar for frequent sites
- ✅ Never type financial sites manually

### 2. Enable Autocomplete

Let your browser autocomplete URLs from history:
- Start typing "face..." and let it complete to `facebook.com`
- This prevents typos

### 3. Check the Address Bar Carefully

Before entering any credentials:
- ✅ Read the ENTIRE domain slowly
- ✅ Look for the lock icon (HTTPS)
- ✅ Check for spelling errors
- ✅ Verify the exact domain matches your bookmark

### 4. Use Password Managers

Password managers like **1Password**, **LastPass**, or **Bitwarden**:
- Only autofill passwords on the EXACT correct domain
- Won't autofill on `paypa1.com` if you saved password for `paypal.com`
- **This is automatic typosquatting protection!**

### 5. Enable Two-Factor Authentication (2FA)

Even if you accidentally enter credentials on a typosquat site:
- Attackers can't log in without your 2FA code
- This buys you time to change your password

## If You Suspect a Typosquat

1. **Don't enter any information** - Close the tab immediately
2. **Clear your browser cache** - Just in case
3. **Change your password** if you entered credentials
4. **Report it** to the real company and authorities
5. **Scan for malware** - Some typosquats install malware

## Key Takeaways

1. **Typosquatting exploits tiny misspellings** - One wrong character can lead to a fake site
2. **Use bookmarks for important sites** - Never type financial or sensitive sites manually
3. **Password managers protect you** - They won't autofill on wrong domains
4. **Look for character substitutions** - 1 for L, 0 for O, RN for M
5. **Double-check before logging in** - Read the full URL carefully every time

---

## Final Module Summary

You've completed **URL Inspection & Link Safety**! You now know how to:

✅ Identify suspicious domain names and spoofing techniques
✅ Safely hover over links to preview destinations
✅ Handle URL shorteners securely
✅ Recognize and avoid typosquatting attacks

**Next Steps:**
- Practice hovering over every link in your emails for a week
- Bookmark all your important sites (bank, email, work apps)
- Set up a password manager if you haven't already

**Remember:** When in doubt, navigate manually by typing the URL yourself or using bookmarks. It's always safer than clicking links in emails!

---

**Time to complete:** ~10 minutes
**Difficulty:** Beginner
**Key skill:** URL analysis and link safety
