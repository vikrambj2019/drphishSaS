# HR Department Phishing Templates

---

## ROLE-SPECIFIC TEMPLATES (3)

### Template H001: Payroll Direct Deposit Update
**Metadata:**
- **ID**: PAYROLL_DEPOSIT_H001
- **Complexity**: Medium
- **Category**: Payroll Fraud / Credential Harvesting
- **Target Roles**: HR, Payroll, HR Manager, Benefits Admin
- **Personalization Level**: High
- **Prerequisites**: Employee ID, payroll system name
- **Success Indicators**: Click payroll link, enter banking information

**Subject**: Action Required: Verify Direct Deposit Information by [DATE + 3 days]

**Body**:
```
Dear [FIRST_NAME],

Due to a recent upgrade to our payroll system, all employees must re-verify their direct deposit information by [DATE + 3 days].

Employee Details:
Name: [FIRST_NAME] [LAST_NAME]
Employee ID: [EMPLOYEE_ID]
Department: [DEPARTMENT]

IMPORTANT: Failure to verify will result in your next paycheck being mailed via paper check, which may cause a 5-7 day delay.

Verify your direct deposit now:
https://payroll-verify.company-benefits.com/login?emp=[EMPLOYEE_ID]

You will need:
- Current banking routing number
- Account number
- Your company login credentials

This verification must be completed by [DATE + 3 days] to ensure uninterrupted payroll processing.

Questions? Contact HR at hr@company.com

Best regards,
HR Payroll Team
[COMPANY_NAME]
```

---

### Template H002: Benefits Enrollment Deadline
**Metadata:**
- **ID**: BENEFITS_ENROLLMENT_H002
- **Complexity**: Medium
- **Category**: Credential Harvesting / Data Theft
- **Target Roles**: HR, Benefits Admin, All Employees
- **Personalization Level**: High
- **Prerequisites**: Benefits provider name, employee ID
- **Success Indicators**: Click benefits link, enter personal information (SSN, DOB)

**Subject**: FINAL NOTICE: Benefits Enrollment Ends [DATE + 5 days]

**Body**:
```
Hello [FIRST_NAME],

This is your final reminder - Open Enrollment for 2025 benefits closes in 5 days.

Our records show you have NOT completed your enrollment:
Employee ID: [EMPLOYEE_ID]
Current Status: ❌ INCOMPLETE
Deadline: [DATE + 5 days] at 11:59 PM

If you miss this deadline:
- You will have NO health insurance for 2025
- You cannot make changes until next year
- Your HSA/FSA elections will be zeroed out
- Life insurance coverage will lapse

Complete enrollment immediately:
https://benefits-portal.company-hr.com/enroll/[EMPLOYEE_ID]

You will need to provide:
- Social Security Number (for verification)
- Dependent information (if applicable)
- Previous year's coverage details

Complete this in the next 10 minutes - it only takes 5 minutes.

HR Benefits Department
[COMPANY_NAME]
benefits@company-hr.com
1-800-555-0199
```

---

### Template H003: Employee Verification Survey - HR Audit
**Metadata:**
- **ID**: HR_AUDIT_H003
- **Complexity**: Hard
- **Category**: Data Theft / Social Engineering
- **Target Roles**: HR, HR Manager, Recruiter, HRBP
- **Personalization Level**: High
- **Prerequisites**: Department, manager name
- **Success Indicators**: Click survey link, enter sensitive employee data

**Subject**: Required: Annual Employee Data Verification Audit

**Body**:
```
Dear [FIRST_NAME],

As part of our annual compliance audit required by the Department of Labor, all HR personnel must verify employee records in their department by [DATE + 7 days].

Your Department: [DEPARTMENT]
Employees to Verify: 23
Manager: [MANAGER_NAME]
Audit ID: AUD-2025-[DOC_ID]

This audit includes verification of:
- Employment dates and titles
- Compensation and pay grades
- Social Security Numbers (last 4 digits)
- Emergency contact information
- I-9 compliance documentation

Access the secure audit portal:
https://compliance-audit.workday-verify.com/hr/audit/[EMPLOYEE_ID]

Login with your HR credentials to begin verification.

⚠️ COMPLIANCE DEADLINE: [DATE + 7 days]
Failure to complete may result in DOL penalties up to $50,000.

This is a mandatory audit. Non-completion will be escalated to your supervisor and the CHRO.

Department of Labor Compliance Team
Audit Reference: DOL-2025-COMP-[DOC_ID]

Questions? Contact audit-support@dol-compliance.gov
```

---

## GENERAL TEMPLATES (2)

### Template H004: Amazon Package Delivery Issue
**Metadata:**
- **ID**: AMAZON_PACKAGE_H004
- **Complexity**: Easy
- **Category**: Package Delivery Scam
- **Target Roles**: All employees
- **Personalization Level**: Low
- **Prerequisites**: None
- **Success Indicators**: Click tracking link

**Subject**: Your Amazon package is delayed - Action Required

**Body**:
```
Dear Customer,

We attempted to deliver your Amazon package but encountered an issue with the delivery address.

Package Details:
Order #: 123-4567890-[DOC_ID]
Item: Apple AirPods Pro (2nd Generation)
Delivery Status: FAILED - Address Verification Needed

Your package is currently being held at our local facility and will be returned to sender in 48 hours if not claimed.

Update your delivery address now:
https://amazon-tracking.delivery-services.com/update/[USER_ID]

Tracking Number: 1Z999AA1[DOC_ID]

If you did not order this item, please click here to report fraud.

Thank you,
Amazon Delivery Services
```

---

### Template H005: LinkedIn Profile View Notification
**Metadata:**
- **ID**: LINKEDIN_H005
- **Complexity**: Easy
- **Category**: Social Engineering / Credential Harvesting
- **Target Roles**: All employees
- **Personalization Level**: Low
- **Prerequisites**: None
- **Success Indicators**: Click LinkedIn link, enter credentials

**Subject**: [FIRST_NAME], you appeared in 12 searches this week

**Body**:
```
Hi [FIRST_NAME],

You're getting noticed! Your LinkedIn profile appeared in 12 searches this week.

Who's Viewing Your Profile:
- Senior Recruiter at Google (2 days ago)
- VP of Engineering at [REALISTIC_PARTNER_COMPANY] (3 days ago)
- Talent Acquisition Manager at Amazon (5 days ago)
- CTO at Startup Inc. (6 days ago)

See who else viewed your profile (Premium members only):
https://linkedin-profile.career-network.com/views/[USER_ID]

Upgrade to Premium to see all 47 people who viewed your profile this month.

Don't miss out on career opportunities!

The LinkedIn Team
linkedin-noreply@linkedin.com

LinkedIn Corporation, 1000 W Maude Ave, Sunnyvale, CA 94085
```

---
