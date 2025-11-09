# Phishing Email Template Database

## Template Metadata Schema

Each email template should include the following metadata:
- **ID**: Unique identifier
- **Complexity**: Easy | Medium | Hard | Very Hard
- **Category**: Type of phishing attack
- **Target Roles**: Specific job titles/departments this email targets
- **Personalization Level**: Low | Medium | High
- **Prerequisites**: What user data/history is needed
- **Success Indicators**: What constitutes a "click" or "fall"

---

## Email Templates

### Template 001: IT Password Reset
**Metadata:**
- **ID**: IT_PASSWORD_001
- **Complexity**: Easy
- **Category**: Credential Harvesting
- **Target Roles**: All employees
- **Personalization Level**: Low
- **Prerequisites**: None (cold start friendly)
- **Success Indicators**: Click on reset link, enter credentials

**Subject**: Urgent: Your password will expire in 24 hours

**Body**:
```
Dear [FIRST_NAME],

Your company password will expire in 24 hours. To avoid account lockout, please reset your password immediately.

Click here to reset: https://password-reset.xxx.com/[USER_ID]

IT Security Team
[COMPANY_NAME]
```

**Landing Page**: Fake company login portal requesting current and new password

---

### Template 002: CEO Urgent Request
**Metadata:**
- **ID**: CEO_URGENT_002
- **Complexity**: Medium
- **Category**: Business Email Compromise (BEC)
- **Target Roles**: Finance, Accounting, Executive Assistants
- **Personalization Level**: High
- **Prerequisites**: CEO name, user's role, company structure knowledge
- **Success Indicators**: Reply to email, click on attachment

**Subject**: URGENT - Confidential Request

**Body**:
```
[FIRST_NAME],

I need you to handle a confidential matter immediately. I'm in meetings all day and cannot take calls.

Please review the attached invoice and process payment by end of day. This is time-sensitive for a critical vendor.

Let me know when complete.

[CEO_NAME]
Sent from my iPhone
```

**Attachment**: Fake invoice PDF with malicious link

---

### Template 003: HR Benefits Update
**Metadata:**
- **ID**: HR_BENEFITS_003
- **Complexity**: Easy
- **Category**: Credential Harvesting
- **Target Roles**: All employees
- **Personalization Level**: Medium
- **Prerequisites**: Employee benefits provider name
- **Success Indicators**: Click benefits link, enter SSN/personal info

**Subject**: Action Required: Update Your Benefits Information

**Body**:
```
Dear [FIRST_NAME],

Due to recent policy changes, all employees must verify their benefits enrollment by [DATE + 7 days].

Your current plan: [BENEFIT_PLAN_NAME]
Employee ID: [EMPLOYEE_ID]

Update your information here: https://benefits-portal.xxx.com/verify

Failure to complete this by the deadline may result in loss of coverage.

Best regards,
HR Benefits Team
```

**Landing Page**: Fake benefits portal requesting SSN, DOB, and login credentials

---

### Template 004: Microsoft Teams Security Alert
**Metadata:**
- **ID**: TEAMS_SECURITY_004
- **Complexity**: Hard
- **Category**: Credential Harvesting + Social Engineering
- **Target Roles**: Heavy Microsoft Teams users, IT-savvy employees
- **Personalization Level**: High
- **Prerequisites**: Recent Teams usage, knowledge of company's Microsoft setup
- **Success Indicators**: Click security link, download "security tool"

**Subject**: Microsoft Teams Security Alert - Unusual Activity Detected

**Body**:
```
Hello [FIRST_NAME],

Our security systems detected unusual login activity on your Microsoft Teams account:

Login Details:
- Time: [RECENT_TIMESTAMP]
- Location: [FOREIGN_LOCATION]
- Device: Unknown iPhone
- IP: 192.168.xxx.xxx

If this was not you, secure your account immediately:
https://security-check.xxx.com/teams-verify/[USER_ID]

This link expires in 2 hours for security purposes.

Microsoft Security Team
```

**Landing Page**: Sophisticated fake Microsoft login with MFA simulation

---

### Template 005: DocuSign Document Review
**Metadata:**
- **ID**: DOCUSIGN_005
- **Complexity**: Very Hard
- **Category**: Malware Delivery + Credential Harvesting
- **Target Roles**: Legal, Contracts, Business Development
- **Personalization Level**: High
- **Prerequisites**: Knowledge of recent company deals/contracts, DocuSign usage
- **Success Indicators**: Click document link, download file, enter credentials

**Subject**: DocuSign: Document Requiring Your Signature - [CONTRACT_NAME]

**Body**:
```
Dear [FIRST_NAME],

You have received a document from [REALISTIC_PARTNER_COMPANY] that requires your electronic signature.

Document: [CONTRACT_TYPE] Agreement
From: [PARTNER_CONTACT_NAME] ([PARTNER_EMAIL])
Priority: High
Due Date: [DATE + 3 days]

Review and Sign Document: https://docusign-secure.xxx.com/sign/[DOC_ID]

Document Summary:
- Pages: 12
- Signatures Required: 2
- Your Role: [USER_TITLE]

If you have any questions about this document, please contact [PARTNER_CONTACT_NAME] directly.

Best regards,
DocuSign Signature Service
```

**Landing Page**: Highly realistic DocuSign interface requiring login and "document" download

---

## API Selection Logic Guidelines

### User Profiling Parameters:
- **Role/Department**: IT, Finance, HR, Legal, Sales, Marketing, Executive
- **Seniority Level**: Entry, Mid, Senior, Executive
- **Previous Campaign History**: Click rate, report rate, improvement trends
- **Technical Sophistication**: Based on role and previous responses
- **Risk Profile**: High-value targets (finance, executives) vs. general population

### Difficulty Progression:
1. **Cold Start**: Begin with Easy-Medium complexity
2. **Failed Previous**: If user clicked, maintain or slightly increase difficulty
3. **Successful Previous**: If user reported/didn't click, increase difficulty
4. **Consistent Success**: Move to Very Hard templates with high personalization

### Personalization Triggers:
- **Low**: Generic templates with basic name insertion
- **Medium**: Role-based content, company-specific details
- **High**: Individual research, recent events, specific relationships

### Campaign Spacing:
- **Minimum Gap**: 2 weeks between emails to same user
- **Optimal Frequency**: 1-2 emails per month maximum
- **Seasonal Considerations**: Tax season (finance), benefits enrollment (HR), etc.

---

## Template Variables Reference

### Standard Variables:
- `[FIRST_NAME]`: User's first name
- `[LAST_NAME]`: User's last name  
- `[EMAIL]`: User's email address
- `[COMPANY_NAME]`: Company name
- `[USER_TITLE]`: Job title
- `[DEPARTMENT]`: Department name
- `[EMPLOYEE_ID]`: Employee ID number
- `[MANAGER_NAME]`: Direct manager's name

### Dynamic Variables:
- `[DATE + X days]`: Current date plus X days
- `[RECENT_TIMESTAMP]`: Realistic recent timestamp
- `[FOREIGN_LOCATION]`: Random foreign location
- `[REALISTIC_PARTNER_COMPANY]`: AI-selected realistic business partner
- `[CONTRACT_TYPE]`: Appropriate contract type for user's role

### Complexity Escalation:
- **Easy**: Obvious spelling errors, generic content, suspicious domains
- **Medium**: Professional appearance, company-specific details, realistic urgency
- **Hard**: Perfect formatting, sophisticated social engineering, insider knowledge
- **Very Hard**: Advanced personalization, current events integration, multi-vector attacks

