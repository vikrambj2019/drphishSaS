# Technology/IT Department Phishing Templates

---

## ROLE-SPECIFIC TEMPLATES (3)

### Template T001: GitHub Security Alert - Suspicious Activity
**Metadata:**
- **ID**: GITHUB_SECURITY_T001
- **Complexity**: Medium
- **Category**: Developer Tool Compromise
- **Target Roles**: Software Engineer, Developer, DevOps, IT
- **Personalization Level**: High
- **Prerequisites**: Knowledge of company GitHub usage
- **Success Indicators**: Click security link, enter GitHub credentials

**Subject**: [Security Alert] Unusual access detected on your GitHub account

**Body**:
```
Hi [FIRST_NAME],

We detected unusual activity on your GitHub account and have temporarily limited access as a security precaution.

Suspicious Activity Detected:
Time: [RECENT_TIMESTAMP]
Location: [FOREIGN_LOCATION]
IP Address: 185.220.101.47
Action: Attempted repository clone
Repository: [COMPANY_NAME]/production-api

If this was you, please verify your identity to restore full access:
https://github-security.verify-account.com/auth/[USER_ID]

If this was NOT you:
1. Secure your account immediately
2. Review recent commits and pull requests
3. Rotate any API keys or tokens

This security check expires in 2 hours. After that, your account will be locked and you'll need to contact your organization admin.

Best regards,
GitHub Security Team
security@github.com

GitHub, Inc. | 88 Colin P Kelly Jr St, San Francisco, CA 94107
```

---

### Template T002: AWS Console - Unusual Billing Alert
**Metadata:**
- **ID**: AWS_BILLING_T002
- **Complexity**: Hard
- **Category**: Cloud Services Compromise
- **Target Roles**: DevOps, Cloud Engineer, IT Manager, SRE
- **Personalization Level**: High
- **Prerequisites**: Knowledge of AWS usage
- **Success Indicators**: Click AWS link, enter AWS credentials

**Subject**: AWS Billing Alert: Unusual charges detected on your account

**Body**:
```
Dear [FIRST_NAME],

Amazon Web Services has detected unusual billing activity on your account that exceeds your normal usage patterns.

Account: [COMPANY_NAME]-production
Account ID: 1234-5678-[DOC_ID]
Region: us-east-1

Unusual Activity Summary:
Service: EC2 Instances
Cost: $8,450.00 (Last 24 hours)
Normal Daily Cost: $120.00
Increase: 7,041%

Resources Created:
- 150 x m5.24xlarge instances (Cryptocurrency mining pattern detected)
- Region: ap-southeast-2 (Sydney)
- Started: [RECENT_TIMESTAMP]

⚠️ IMMEDIATE ACTION REQUIRED

These charges suggest your AWS credentials may be compromised. Review and terminate unauthorized resources immediately:

https://aws-billing.amazon-console.com/security-review?account=[DOC_ID]

If you don't take action within 4 hours:
- Your account will be charged $8,450/day
- Additional instances may be launched
- Your AWS account may be suspended

Secure your account now:
1. Review active resources
2. Rotate access keys
3. Enable MFA if not already active

AWS Billing & Security Team
Amazon Web Services, Inc.
billing-security@aws.amazon.com
```

---

### Template T003: Docker Hub - Repository Access Expiring
**Metadata:**
- **ID**: DOCKER_ACCESS_T003
- **Complexity**: Medium
- **Category**: Developer Tool Compromise
- **Target Roles**: DevOps, Software Engineer, IT, SRE
- **Personalization Level**: Medium
- **Prerequisites**: Knowledge of Docker usage
- **Success Indicators**: Click Docker Hub link, enter credentials

**Subject**: Action Required: Renew access to [COMPANY_NAME] Docker repositories

**Body**:
```
Hello [FIRST_NAME],

Your access to [COMPANY_NAME]'s private Docker Hub repositories will expire in 48 hours due to our updated security policy.

Your Account:
Username: [FIRST_NAME].[LAST_NAME]
Email: [EMAIL]
Team: [DEPARTMENT]
Access Level: Read/Write

Repositories you'll lose access to:
- [COMPANY_NAME]/api-gateway
- [COMPANY_NAME]/auth-service
- [COMPANY_NAME]/database-migrations
- [COMPANY_NAME]/frontend-app
- [COMPANY_NAME]/worker-queue

This will break your CI/CD pipelines and local development environment.

Renew your access immediately:
https://hub.docker.com/renew-access/[USER_ID]

You'll need to:
1. Re-authenticate with your Docker Hub credentials
2. Accept updated Terms of Service
3. Re-verify your email address

Deadline: [DATE + 2 days] at 5:00 PM EST

After this deadline, you'll need to submit a request through IT helpdesk (3-5 business days).

Docker Hub Team
team@docker.com
```

---

## GENERAL TEMPLATES (2)

### Template T004: Microsoft Teams Security Warning
**Metadata:**
- **ID**: TEAMS_SECURITY_T004
- **Complexity**: Hard
- **Category**: Credential Harvesting + Social Engineering
- **Target Roles**: All employees
- **Personalization Level**: High
- **Prerequisites**: Knowledge of Microsoft Teams usage
- **Success Indicators**: Click security link, enter Microsoft credentials

**Subject**: Microsoft Teams Security Alert - Unusual sign-in activity

**Body**:
```
Hello [FIRST_NAME],

We detected an unusual sign-in to your Microsoft Teams account from an unrecognized device.

Sign-in Details:
Date/Time: [RECENT_TIMESTAMP]
Location: [FOREIGN_LOCATION]
Device: iPhone 14 Pro
Browser: Safari 17.2
IP Address: 192.168.xxx.xxx

Recent Activity from this device:
- Viewed 15 private team conversations
- Downloaded 8 confidential files
- Accessed "Executive Leadership" team
- Exported chat history

If this was you:
Click here to confirm: https://login.microsoftonline.verify-signin.com/confirm/[USER_ID]

If this was NOT you (recommended action):
Secure your account immediately: https://login.microsoftonline.verify-signin.com/secure/[USER_ID]

For your security, we've temporarily limited access to:
- Private team channels
- File downloads
- External sharing
- Meeting recordings

You have 2 hours to verify this activity before your account is locked.

Microsoft Security Team
Microsoft Corporation
1 Microsoft Way, Redmond, WA 98052

This is an automated security message. Do not reply to this email.
```

---

### Template T005: Google Drive - Shared Document Notification
**Metadata:**
- **ID**: GDRIVE_SHARE_T005
- **Complexity**: Medium
- **Category**: Credential Harvesting
- **Target Roles**: All employees
- **Personalization Level**: Medium
- **Prerequisites**: None
- **Success Indicators**: Click Drive link, enter Google credentials

**Subject**: [MANAGER_NAME] shared "Q1 2025 Budget - Confidential.xlsx" with you

**Body**:
```
[MANAGER_NAME] has shared a file with you on Google Drive

Q1 2025 Budget - Confidential.xlsx

[MANAGER_NAME] ([MANAGER_NAME]@[COMPANY_NAME].com) has invited you to view the following file:

File: Q1 2025 Budget - Confidential.xlsx
Type: Excel Spreadsheet
Size: 2.4 MB
Shared: [RECENT_TIMESTAMP]

Open in Google Drive: https://drive-google.cloud-share.com/file/d/1x[DOC_ID]/view

Message from [MANAGER_NAME]:
"[FIRST_NAME] - Please review the Q1 budget numbers and let me know if your department allocations look correct. Need your approval by EOD tomorrow. Thanks!"

This file will expire in 24 hours for security reasons.

If you don't have a Google account, you'll be prompted to create one to view this file.

Google Drive Team
drive-noreply@google.com

Google LLC, 1600 Amphitheatre Parkway, Mountain View, CA 94043, USA
```

---
