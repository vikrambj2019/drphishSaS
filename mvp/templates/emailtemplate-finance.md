# Finance Department Phishing Templates

---

## ROLE-SPECIFIC TEMPLATES (3)

### Template F001: Vendor Invoice Payment Request
**Metadata:**
- **ID**: VENDOR_INVOICE_F001
- **Complexity**: Medium
- **Category**: BEC / Payment Fraud
- **Target Roles**: Finance, Accounting, Accounts Payable
- **Personalization Level**: High
- **Prerequisites**: Knowledge of company vendors
- **Success Indicators**: Reply to email, click payment link

**Subject**: Re: Outstanding Invoice #[DOC_ID] - Payment Due

**Body**:
```
Hi [FIRST_NAME],

Following up on our previous conversation regarding invoice #[DOC_ID] for services rendered in Q4.

We haven't received payment yet and wanted to ensure it wasn't lost in the transition. Our banking details have recently changed:

New Account Details:
Bank: First National Bank
Account: 9876543210
Routing: 123456789

Please process payment of $47,250.00 by [DATE + 3 days] to avoid late fees.

Let me know once the transfer is initiated.

Best regards,
Jennifer Martinez
Accounts Receivable | [REALISTIC_PARTNER_COMPANY]
jmartinez@[REALISTIC_PARTNER_COMPANY].com
```

---

### Template F002: Wire Transfer Approval - CEO Request
**Metadata:**
- **ID**: CEO_WIRE_F002
- **Complexity**: Hard
- **Category**: CEO Fraud / BEC
- **Target Roles**: Finance, CFO, Finance Manager, Accounting
- **Personalization Level**: High
- **Prerequisites**: CEO name, user's role
- **Success Indicators**: Reply with confirmation, initiate wire transfer

**Subject**: Confidential - Wire Transfer Needed Today

**Body**:
```
[FIRST_NAME],

I'm tied up in acquisition meetings all day and need your help with something time-sensitive.

We need to wire $125,000 to complete a confidential vendor agreement before market close. I'll send you the wire instructions separately for security reasons.

This is highly confidential - please don't discuss with anyone until the announcement next week.

Can you handle this by 3pm today? Just reply "yes" and I'll send the wire details.

Thanks,
[CEO_NAME]

Sent from my iPhone
```

---

### Template F003: Tax Document - IRS Notice
**Metadata:**
- **ID**: IRS_TAX_F003
- **Complexity**: Hard
- **Category**: Government Impersonation
- **Target Roles**: Finance, Accounting, CFO, Tax Manager
- **Personalization Level**: Medium
- **Prerequisites**: Company name, employee ID
- **Success Indicators**: Click on IRS link, download document

**Subject**: IRS Notice - CP14 Balance Due for [COMPANY_NAME]

**Body**:
```
INTERNAL REVENUE SERVICE
Department of the Treasury

NOTICE: CP14
TAX YEAR: 2024
TAXPAYER ID: [EMPLOYEE_ID]
NOTICE DATE: [DATE + 0 days]

Dear [COMPANY_NAME] Tax Representative,

Our records indicate an outstanding balance of $18,450.00 for tax year 2024.

Amount Due: $18,450.00
Payment Due Date: [DATE + 14 days]
Penalty if Late: $2,767.50

To avoid additional penalties and interest, please:
1. Review your tax notice online: https://irs-payment-portal.verify-account.com/notice/[EMPLOYEE_ID]
2. Submit payment immediately
3. Contact us if you believe this is an error

Failure to respond within 14 days will result in collection action.

IRS Compliance Department
1-800-555-0147 (M-F 8am-5pm EST)

This is an official notice from the Internal Revenue Service.
```

---

## GENERAL TEMPLATES (2)

### Template F004: IT Security - Password Expiration
**Metadata:**
- **ID**: IT_PASSWORD_F004
- **Complexity**: Easy
- **Category**: Credential Harvesting
- **Target Roles**: All employees
- **Personalization Level**: Low
- **Prerequisites**: None
- **Success Indicators**: Click password reset link, enter credentials

**Subject**: [COMPANY_NAME] Security Alert: Password Expires in 24 Hours

**Body**:
```
Dear [FIRST_NAME],

Your [COMPANY_NAME] password will expire in 24 hours due to our new security policy.

To avoid account lockout, please reset your password immediately:
https://password-reset.company-portal.com/reset?id=[USER_ID]

Required password criteria:
- Minimum 8 characters
- At least 1 uppercase letter
- At least 1 number
- At least 1 special character

If you don't reset within 24 hours, you will be locked out and need to contact IT helpdesk.

IT Security Team
[COMPANY_NAME]
support@company-it.com
```

---

### Template F005: Office 365 Storage Limit Warning
**Metadata:**
- **ID**: O365_STORAGE_F005
- **Complexity**: Medium
- **Category**: Credential Harvesting
- **Target Roles**: All employees
- **Personalization Level**: Medium
- **Prerequisites**: Email address
- **Success Indicators**: Click storage link, enter Microsoft credentials

**Subject**: Action Required: Your mailbox is 95% full

**Body**:
```
Hello [FIRST_NAME],

Your Microsoft 365 mailbox ([EMAIL]) has reached 95% of its storage capacity (4.75 GB / 5.00 GB).

Current Status:
Storage Used: 4.75 GB
Storage Limit: 5.00 GB
Available: 250 MB

When your mailbox reaches 100%, you will:
- Stop receiving new emails
- Be unable to send emails
- Lose access to archived messages

Take action now:
https://office365-storage.microsoft-account.com/expand?user=[USER_ID]

Options available:
1. Upgrade to 50GB storage (Recommended)
2. Archive old emails
3. Delete unnecessary items

This is an automated message from Microsoft 365.
Support: ms-support@office365-help.com
```

---
