# LangGraph Module Selector - Simulation Report

**Generated:** 2025-11-01 19:13:01

**Scenarios Tested:** 5

## Executive Summary

- **Total Processing Time:** 125338.57ms
- **Average Time per Scenario:** 25067.71ms
- **Overall Validation Success Rate:** 48.0% (12/25)

---

## Detailed Scenario Results

### Scenario 1: First-Time Finance Manager Clicks BEC Email

**Description:** Finance Manager with no prior phishing clicks suddenly clicks a sophisticated CEO wire transfer email. Critical risk due to role + attack type.

#### User Context

- **Name:** Alex Chen
- **Role:** Finance Manager - Finance
- **History:** 1 clicks, 0 reports, 0 successes
- **Trend:** stable (improvement rate: 0.0)

#### Clicked Email

- **Template:** CEO_WIRE_F002
- **Category:** CEO Fraud / BEC
- **Complexity:** Hard
- **Subject:** _Urgent: Acquisition Wire Transfer - Confidential_

#### LangGraph Agent Reasoning

**Node 1: Failure Analysis**

- Attack Category: BEC
- Complexity: None
- Tactics: urgency, authority, confidentiality, financial context
- Reasoning: _The phishing email exploited urgency by claiming an immediate need for a wire transfer related to an acquisition, which is a common scenario in finance. The authority of the CEO's name and the confidential nature of the request made it more convincing, especially for someone in a finance role who may feel pressured to act quickly on such requests. Alex's familiarity with financial transactions and the lack of robust training on recognizing phishing attempts likely contributed to the failure to identify the email as a scam._

**Node 2: Gap Analysis**

- Primary Weakness: **Failure to verify the sender's email address**
- Risk Level: **critical**
- Pattern: This is a new issue as this is the first recorded click by the user, indicating a lack of prior exposure to similar phishing attempts.
- Recommendation: _Immediate training on identifying phishing attempts and verifying email authenticity should be provided. Additionally, the user's manager should be notified of this incident to implement further oversight and support._

**Node 3: Module Scoring**

**Node 4: Final Assignments**

1. **bec-awareness**
   - Priority: critical
   - Due: 2023-11-01

2. **email-auth-basics**
   - Priority: critical
   - Due: 2023-11-01

#### Validation Results

**Score: 4/5 checks passed**

- ✗ Primary Weakness Match
- ✓ Risk Level Match
- ✓ Modules Count Match
- ✓ Top Module Match
- ✓ Priority Match

**Processing Time:** 36171.07ms

---

### Scenario 2: Repeat Clicker - Credential Harvesting Pattern

**Description:** HR Coordinator has clicked 3 credential harvesting emails in 2 months. Shows systemic lack of credential protection awareness.

#### User Context

- **Name:** Morgan Taylor
- **Role:** HR Coordinator - Human Resources
- **History:** 3 clicks, 2 reports, 2 successes
- **Trend:** declining (improvement rate: -0.3)

#### Clicked Email

- **Template:** BENEFITS_PORTAL_H003
- **Category:** Credential Harvesting
- **Complexity:** Medium
- **Subject:** _Action Required: Update Your Benefits Information_

#### LangGraph Agent Reasoning

**Node 1: Failure Analysis**

- Attack Category: Credential Harvesting
- Complexity: None
- Tactics: urgency, authority, familiarity, social proof
- Reasoning: _The phishing email employed urgency by stating that immediate action was required to update benefits information, creating pressure on the recipient to act quickly without thinking. Additionally, it leveraged authority by mimicking official company communications, making it appear legitimate to someone in HR who is accustomed to managing employee benefits. Morgan's role likely made her more susceptible to such requests, as she regularly deals with sensitive employee information and may not have been vigilant about verifying the source._

**Node 2: Gap Analysis**

- Primary Weakness: **Inability to verify the legitimacy of requests, particularly those that create a sense of urgency or authority.**
- Risk Level: **critical**
- Pattern: This is a repeated failure, as the user has clicked on similar credential harvesting emails multiple times, indicating a lack of effective learning from past incidents.
- Recommendation: _Immediate training on phishing awareness and verification techniques, along with manager notification to address the high-risk behavior._

**Node 3: Module Scoring**

**Node 4: Final Assignments**

1. **pressure-tactics**
   - Priority: critical
   - Due: 2023-11-01

2. **email-auth-basics**
   - Priority: critical
   - Due: 2023-11-01

#### Validation Results

**Score: 1/5 checks passed**

- ✗ Primary Weakness Match
- ✗ Risk Level Match
- ✓ Modules Count Match
- ✗ Top Module Match
- ✗ Priority Match

**Processing Time:** 34699.82ms

---

### Scenario 3: Cross-Category Clicker - Needs Fundamentals

**Description:** IT Engineer has clicked 4 different types of phishing (BEC, credential, malware, domain spoof). Lacks foundational email security knowledge.

#### User Context

- **Name:** Jordan Kim
- **Role:** IT Engineer - Information Technology
- **History:** 4 clicks, 3 reports, 3 successes
- **Trend:** stable (improvement rate: -0.1)

#### Clicked Email

- **Template:** GITHUB_SECURITY_T005
- **Category:** Credential Harvesting + Domain Spoofing
- **Complexity:** Very Hard
- **Subject:** _Critical: Suspicious Activity on Your GitHub Account_

#### LangGraph Agent Reasoning

**Node 1: Failure Analysis**

- Attack Category: Credential Harvesting + Domain Spoofing
- Complexity: None
- Tactics: urgency, authority, social proof, familiarity, link manipulation
- Reasoning: _The phishing email created a sense of urgency by claiming there was 'suspicious activity' on the user's GitHub account, prompting immediate action. The use of authority was evident as it appeared to come from a trusted source, GitHub, which is familiar to IT professionals. Additionally, the complexity of the attack, combined with the user's role in IT, may have led to overconfidence in their ability to identify phishing attempts, resulting in a missed opportunity to scrutinize the email's authenticity._

**Node 2: Gap Analysis**

- Primary Weakness: **Failure to verify the sender's email address**
- Risk Level: **high**
- Pattern: This is a repeated failure as the user has clicked on multiple phishing emails, including credential harvesting and CEO fraud, indicating a lack of vigilance in identifying phishing attempts.
- Recommendation: _Immediate training on email verification and URL checking, followed by a notification to the user's manager regarding the high click rate on phishing emails._

**Node 3: Module Scoring**

**Node 4: Final Assignments**

1. **email-auth-basics**
   - Priority: critical
   - Due: 2023-11-01

2. **url-inspection**
   - Priority: critical
   - Due: 2023-11-01

#### Validation Results

**Score: 3/5 checks passed**

- ✗ Primary Weakness Match
- ✓ Risk Level Match
- ✓ Modules Count Match
- ✓ Top Module Match
- ✗ Priority Match

**Processing Time:** 38223.06ms

---

### Scenario 4: High Performer - Advanced Attack Only

**Description:** Security-aware exec has successfully reported 10 phishing emails, but clicked 1 advanced homograph attack. Only needs advanced training.

#### User Context

- **Name:** Riley Zhang
- **Role:** VP of Operations - Executive
- **History:** 1 clicks, 10 reports, 10 successes
- **Trend:** improving (improvement rate: 0.8)

#### Clicked Email

- **Template:** HOMOGRAPH_ADVANCED_001
- **Category:** Advanced Domain Spoofing / Homograph Attack
- **Complexity:** Very Hard
- **Subject:** _Security Alert: Verify Your Dropbox Account_

#### LangGraph Agent Reasoning

**Node 1: Failure Analysis**

- Attack Category: Unknown
- Complexity: None
- Reasoning: _Error during analysis: 'str' object has no attribute 'get'_

**Node 2: Gap Analysis**

- Primary Weakness: **General phishing awareness**
- Risk Level: **medium**
- Pattern: None
- Recommendation: _Assign foundational training (fallback due to error)_

**Node 3: Module Scoring**

**Node 4: Final Assignments**

#### Validation Results

**Score: 2/5 checks passed**

- ✗ Primary Weakness Match
- ✓ Risk Level Match
- ✓ Modules Count Match
- ✗ Top Module Match
- ✗ Priority Match

**Processing Time:** 7986.49ms

---

### Scenario 5: User with Progress - Continuing Journey

**Description:** Sales rep clicked twice before, completed 2 modules, now clicks social engineering email. System should recognize progress and assign next-level training.

#### User Context

- **Name:** Avery Johnson
- **Role:** Sales Representative - Sales
- **History:** 2 clicks, 3 reports, 3 successes
- **Trend:** improving (improvement rate: 0.2)

#### Clicked Email

- **Template:** VENDOR_PRETEXTING_002
- **Category:** Social Engineering / Pretexting
- **Complexity:** Hard
- **Subject:** _Important: Vendor Portal Credentials Expiring Soon_

#### LangGraph Agent Reasoning

**Node 1: Failure Analysis**

- Attack Category: Unknown
- Complexity: None
- Reasoning: _Error during analysis: 'str' object has no attribute 'get'_

**Node 2: Gap Analysis**

- Primary Weakness: **General phishing awareness**
- Risk Level: **medium**
- Pattern: None
- Recommendation: _Assign foundational training (fallback due to error)_

**Node 3: Module Scoring**

**Node 4: Final Assignments**

#### Validation Results

**Score: 2/5 checks passed**

- ✗ Primary Weakness Match
- ✓ Risk Level Match
- ✓ Modules Count Match
- ✗ Top Module Match
- ✗ Priority Match

**Processing Time:** 8258.13ms

---

## Conclusions

### Agent Performance

- Average modules assigned per scenario: 1.2
- Risk level distribution: {'critical': 2, 'high': 1, 'medium': 2}

### Validation Insights

- **Primary Weakness Match:** 0% (0/5)
- **Risk Level Match:** 80% (4/5)
- **Modules Count Match:** 100% (5/5)
- **Top Module Match:** 40% (2/5)
- **Priority Match:** 20% (1/5)

---

_Report generated by DrPhishSaaS MVP Simulation Framework_
