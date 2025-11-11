---
id: safe-attachments
title: Attachment Safety & Malware Prevention
description: Identify dangerous file types and handle attachments safely
difficulty: intermediate
estimated_time_minutes: 12
tags: [attachments, malware, file-types, macros, sandboxing]
prerequisites: []
learning_outcomes:
  - Identify dangerous file types and extensions
  - Understand macro-enabled document risks
  - Learn sandboxing and safe attachment handling
  - Verify attachment legitimacy
sections:
  - id: dangerous-file-types
    title: Dangerous File Types & Extensions
    duration_minutes: 4
  - id: macro-documents
    title: Macro-Enabled Documents (.docm, .xlsm)
    duration_minutes: 3
  - id: sandboxing
    title: Sandboxing & Safe Opening Practices
    duration_minutes: 3
  - id: attachment-verification
    title: Verifying Attachment Legitimacy
    duration_minutes: 2
---

# Dangerous File Types & Extensions

**Learning Objective:** Quickly identify attachments that deserve extra scrutiny or outright blocking.**

High-risk extensions:

- **Executable files:** `.exe`, `.scr`, `.cmd`, `.bat`, `.ps1` – can run arbitrary code immediately.
- **Compressed archives:** `.zip`, `.rar`, `.7z` – conceal multiple payloads, often password-protected to bypass scanners.
- **Script files:** `.js`, `.vbs`, `.wsf` – launch scripts via Windows scripting hosts.
- **Disk images:** `.iso`, `.img` – mountable volumes carrying hidden executables.

### Naming tricks

- Double extensions: `invoice.pdf.exe`, `timesheet.docm.zip`
- Unicode padding: `Q4Report.pdf .exe` (includes invisible characters)
- Misleading icons: Attackers embed PDF or Word icons into executables.

**Rule:** If the file type is not expected for the task, stop. Validate with the sender using a trusted channel before opening.

# Macro-Enabled Documents (.docm, .xlsm)

Macros automate legitimate workflows but are also a favorite malware delivery method.

Red flags:

- Prompts to “Enable Content” or “Enable Macros” immediately after opening.
- Documents allegedly from external senders that contain blank worksheets or blurred text until macros run.
- Files delivered outside normal collaboration tools (e.g., emailed instead of shared via SharePoint or Google Drive).

### Safe handling workflow

1. Open the document in protected view (default in Microsoft Office).  
2. Read the content without enabling macros; if it’s blank or contains garbled instructions, assume malicious intent.  
3. Confirm with the sender via phone or chat before enabling macros—even internal colleagues can have compromised accounts.  
4. If macros are required for business, request the file be shared through a vetted channel with digital signatures.

# Sandboxing & Safe Opening Practices

Sandboxing isolates suspicious attachments from your primary environment.

- **Use company-provided sandbox tools** (e.g., Windows Sandbox, detonation portals) for untrusted files.
- **Upload suspicious attachments** to the security-approved analysis portal rather than running locally.
- **Keep endpoint protection enabled**; do not disable antivirus or EDR just to open a file.

### Quick safety checklist

| Step | Action |
|------|--------|
| 1 | Save the attachment to a quarantine folder (never Desktop/Documents). |
| 2 | Scan with local antivirus or right-click “Scan with Defender.” |
| 3 | If still unsure, upload to the sandbox or forward to security. |

Never open attachments on personal devices or mobile phones just because they seem “safer.” Mixed environments expand risk.

# Verifying Attachment Legitimacy

Before opening, confirm the attachment belongs to a legitimate workflow:

1. **Validate the request context.** Does the sender normally send attachments? Is this part of an ongoing project?
2. **Inspect the message body.** Look for grammatical slips, inconsistent tone, or urgent demands tied to the file.
3. **Check file metadata.** In Windows, right-click → Properties → Details to see author and creation tool.
4. **Use shared drives.** If the sender claims it’s from SharePoint/Drive/Box, access it directly from the platform rather than the email attachment.

If verification fails at any step, do not open the file. Report the message to security with the attachment attached (use the “Report phishing” button or forward to the security mailbox).

**Key takeaway:** Treat unexpected attachments like unknown USB drives—only open them once you’ve authenticated the source, validated the file type, and, when in doubt, run them through sanctioned sandbox workflows.
