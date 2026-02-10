# Product Requirements Document: Dream 100 Operations Overhaul Kit Skill

## Executive Summary

This skill generates a comprehensive "Operations Overhaul Kit" customized to any target niche. The kit contains 25+ deliverables worth $22,000+ in perceived value, designed for Dream 100 outreach where the goal is to make saying "no" feel like leaving money on the table.

**Input:** A target niche (e.g., "RevOps consultancies", "recruiting agencies", "managed IT services")

**Output:** A complete, niche-customized operations overhaul kit containing:
- 6 diagnostic self-assessment tools
- 6 architecture templates
- 5 automation blueprints
- 6 AI prompt templates
- 4 implementation resources
- All packaged in a deliverable format (folder structure with individual files)

---

## Skill Metadata

```yaml
name: dream100-operations-overhaul-kit
description: "Generate a comprehensive Operations Overhaul Kit customized to any target niche for Dream 100 outreach. Use this skill when the user wants to create a high-value lead magnet package for cold outreach, build a Dream 100 gift stack, or generate niche-specific diagnostic and automation resources. Triggers on requests like 'create a Dream 100 kit for [niche]', 'build an operations overhaul package', 'generate lead magnets for [industry]', or any request for creating overwhelming free value for cold outreach purposes."
```

---

## Core Workflow

### Phase 1: Input Gathering

**Required Input:**
- Target niche (e.g., "RevOps consultancies", "recruiting agencies", "property management companies")

**Optional Inputs:**
- Sub-segment qualifiers (revenue range, company size, geography)
- Specific pain points to emphasize
- Particular tools/platforms common in the niche (CRM, PM tools, etc.)
- Custom terminology preferences

### Phase 2: Niche Research

Before generating assets, conduct research to customize all deliverables:

**Research Objectives:**
1. **Operational patterns** - How does this niche typically handle leads, clients, delivery?
2. **Common tech stack** - What CRMs, PM tools, communication platforms do they use?
3. **Industry terminology** - What words do they use for leads, clients, projects, deliverables?
4. **Pain point specifics** - What are the niche-specific manifestations of pipeline lag, workflow debt, backend chaos?
5. **Revenue/volume metrics** - Typical deal sizes, client volumes, team sizes

**Research Sources (use web_search):**
- "[niche] operational challenges"
- "[niche] CRM problems"
- "[niche] scaling issues"
- "[niche] automation needs"
- "[niche] workflow bottlenecks"
- "[niche] common tech stack tools"

**Research Output (internal use only):**
Create a working document with:
- Niche-specific terminology map (e.g., "leads" → "candidates" for recruiting)
- Common tools list (e.g., Bullhorn, Lever for recruiting; HubSpot, Salesforce for RevOps)
- Specific pain point examples
- Typical metrics and KPIs for the niche

### Phase 3: Asset Generation

Generate all assets using niche-specific customization from research.

---

## Deliverable Specifications

### Category 1: Diagnostic Assets

#### 1.1 Pipeline Drop-Off Map
**Purpose:** Identify where leads/opportunities disappear before conversion

**Niche Customization Required:**
- Replace "leads" with niche-appropriate term (candidates, prospects, inquiries)
- Adjust conversion stages to match niche workflow
- Use niche-specific revenue impact examples

**Structure:**
```markdown
# [Niche] Pipeline Drop-Off Map

## How to Use This Map
[2-3 paragraphs explaining purpose and self-diagnostic approach]

## Why This Matters
[Revenue impact framing specific to niche, with example calculations]

## Drop-Off Zone 1: [Niche-Specific First Stage]
### What This Leak Looks Like
[Description using niche terminology]

### Quick Diagnostic
[Step-by-step self-assessment, 30-60 seconds to complete]

### Scoring
[Clear thresholds: Good / Moderate / Critical]

### Impact on Revenue
[Quantified example using niche-typical numbers]

### Corrective Actions
[5 specific fixes they can implement immediately]

### The Next Step You Could Take
[Automation/AI opportunity hint]

[Repeat for 5 total drop-off zones]

## Final Assessment
[Scoring rubric for overall pipeline health]
```

**Drop-Off Zones to Cover:**
1. Capture/intake failures
2. Response time delays
3. Qualification gaps
4. Pipeline stagnation
5. Handoff/conversion failures

**Length:** 3,000-4,000 words
**Format:** Markdown file

---

#### 1.2 CRM Integrity Test
**Purpose:** Audit CRM data quality and reliability

**Niche Customization Required:**
- Reference niche-common CRMs (Bullhorn for recruiting, HubSpot for marketing agencies)
- Use niche-appropriate deal/opportunity terminology
- Adjust typical pipeline values to niche averages

**Structure:**
```markdown
# [Niche] CRM Integrity Test

## How to Use This Test
[Purpose and 2-minute completion promise]

## Why This Matters
[Data integrity impact on forecasting and decisions]

## Test 1: Stage Age Check
[Diagnostic for stagnant deals/opportunities]

## Test 2: Duplicate Record Check
[Diagnostic for data fragmentation]

## Test 3: Last Contact Check
[Diagnostic for one-sided conversations]

## Scoring Your Results
[Combined assessment rubric]

## CRM Self-Check for Founders
[3 quick questions before diving into fixes]

## Final Thoughts
[Summary and path forward]
```

**Length:** 2,500-3,000 words
**Format:** Markdown file

---

#### 1.3 Latency Friction Blueprint
**Purpose:** Identify response time delays killing conversion

**Niche Customization Required:**
- Adjust "lead" terminology
- Use niche-specific channel examples (LinkedIn DMs for B2B, form submissions for services)
- Reference niche-typical response time benchmarks

**Structure:**
```markdown
# [Niche] Latency Friction Blueprint

## How to Use This Blueprint
[Purpose and diagnostic approach]

## Why This Matters
[Response time impact data]

## Drop-Off Zone 1: Inbox-to-Action Delay
[Ownership and notification fragmentation]

## Drop-Off Zone 2: Tool Switching Lag
[Manual platform hopping delays]

## Drop-Off Zone 3: Follow-Up Latency
[Inconsistent follow-up timing]

## Final Assessment
[Combined scoring and priority fixes]
```

**Length:** 2,500-3,000 words
**Format:** Markdown file

---

#### 1.4 Workload Jam Checklist
**Purpose:** Identify task bottlenecks and capacity constraints

**Niche Customization Required:**
- Use niche-specific role titles (Account Manager, Recruiter, Project Manager)
- Reference niche-typical project/client load
- Adjust capacity metrics to niche norms

**Structure:**
```markdown
# [Niche] Workload Jam Checklist

## How to Use This Checklist
[Purpose and team assessment approach]

## Why This Matters
[Capacity constraint impact on delivery and growth]

## Sign 1: Uneven Task Distribution
[Diagnostic for workload imbalance]

## Sign 2: Constant Update Requests
[Diagnostic for visibility gaps]

## Sign 3: Priority Confusion
[Diagnostic for unclear prioritization]

## Sign 4: Hero Employee Dependency
[Diagnostic for single-point-of-failure people]

## Workload Self-Check for Founders
[3 quick team questions]

## Final Assessment
[Combined scoring and intervention priorities]
```

**Length:** 2,000-2,500 words
**Format:** Markdown file

---

#### 1.5 Infrastructure Blind Spot Map
**Purpose:** Comprehensive 6-system operational diagnostic

**Niche Customization Required:**
- Customize all 6 systems to niche workflow
- Use niche terminology throughout
- Reference niche-specific tools and platforms

**Structure:**
```markdown
# [Niche] Infrastructure Blind Spot Map

## How to Use This Map
[Purpose and comprehensive diagnostic approach]

## Why This Matters
[Invisible infrastructure problems impact]

## System 1: [Niche Term] Capture
[Lead/candidate/inquiry capture infrastructure]

## System 2: Follow-Up Rhythm
[Communication consistency and timing]

## System 3: Qualification Logic
[Scoring and prioritization clarity]

## System 4: CRM Integrity
[Data quality and reliability]

## System 5: Delivery Operations
[Client/candidate fulfillment workflow]

## System 6: Client Communication
[Proactive update loops]

## Final Assessment
[6-system combined scoring]
```

**Length:** 4,000-5,000 words
**Format:** Markdown file

---

#### 1.6 AI Readiness Scorecard
**Purpose:** 6-question assessment of system readiness for AI

**Niche Customization Required:**
- Frame questions around niche-specific workflows
- Use niche examples for each readiness gap

**Structure:**
```markdown
# [Niche] AI Readiness Scorecard

## The 6-Question Test

### Question 1: [Niche Term] Capture
How many [leads/candidates/inquiries] came in yesterday across all channels? Does your CRM match?

### Question 2: Follow-Up Rhythm
Do you have a documented follow-up sequence? How many touches? What schedule?

### Question 3: Qualification Logic
Ask three team members to define a qualified [lead/candidate]. Do answers match?

### Question 4: CRM Integrity
Filter your pipeline for [deals/opportunities] with no activity in 7 days. What percentage?

### Question 5: Delivery Operations
Can a new hire understand your core workflows from documentation alone?

### Question 6: Client Communication
Do clients ask the same questions repeatedly?

## Scoring
- 0-1 gaps: AI ready
- 2-3 gaps: Automation ready, not AI ready
- 4-6 gaps: AI will scale dysfunction

## What Each Gap Means
[Explanation of each failure mode]
```

**Length:** 1,500-2,000 words
**Format:** Markdown file

---

### Category 2: Architecture Templates

#### 2.1 CRM Field Architecture Template
**Purpose:** Complete field structure for contacts and deals/opportunities

**Niche Customization Required:**
- Rename "Contact" and "Deal" to niche terms
- Include niche-specific fields (e.g., "Current ATS" for recruiting, "Monthly Retainer" for agencies)
- Reference niche-common CRMs

**Structure:**
```markdown
# [Niche] CRM Field Architecture

## Contact/[Niche Term] Fields

### Primary Fields (Required)
| Field | Type | Purpose |
|-------|------|---------|
| Full Name | Text | Identity |
| Email | Email | Primary contact |
| Phone | Phone | Secondary contact |
| LinkedIn URL | URL | Research and enrichment |
| Role/Title | Text | Decision-maker identification |
| Company | Text | Account association |
| Company Website | URL | Research |
| [Niche-specific field 1] | | |
| [Niche-specific field 2] | | |

### Secondary Enrichment Fields
[Industry, company size, tech stack, etc.]

### AI-Essential Fields
[Qualification tier, score, urgency, etc.]

## Deal/[Niche Term] Fields

### Core Deal Data
[Deal name, value, stage, probability, etc.]

### AI-Essential Fields
[Qualification tier, readiness signals, etc.]

### Structured Notes Template
[Pain points, desired outcomes, timeline, decision process, budget, obstacles]

## Pipeline Stage Structure
[9-stage pipeline with entry/exit criteria]

## Naming Conventions
[Deal naming formula, source taxonomy]

## Validation Rules
[Required fields per stage, data quality rules]
```

**Length:** 2,000-2,500 words
**Format:** Markdown file

---

#### 2.2 Pipeline Stage Blueprint
**Purpose:** 9-stage pipeline with required fields and automation triggers

**Niche Customization Required:**
- Rename stages to niche terminology
- Adjust stage criteria to niche workflow
- Include niche-specific automation triggers

**Structure:**
```markdown
# [Niche] Pipeline Stage Blueprint

## Stage Structure Overview

| Stage | Purpose | Required Fields | Exit Criteria | Automation Trigger |
|-------|---------|-----------------|---------------|-------------------|
| 1. New [Lead/Candidate] | Initial capture | Name, Email, Source | Contact attempted | Auto-assign, notify owner |
| 2. Contacted | First outreach made | Contact date, Method | Response received | Follow-up sequence start |
| ... | | | | |

## Stage 1: New [Lead/Candidate]
### Purpose
[What this stage represents]

### Required Fields Before Entry
[List of mandatory fields]

### Actions Required in This Stage
[What must happen]

### Exit Criteria
[What triggers movement to next stage]

### Automation Triggers
[What fires when entering/exiting]

[Repeat for all 9 stages]

## Stage Movement Rules
[Validation rules, skip prevention, stagnation alerts]
```

**Length:** 1,500-2,000 words
**Format:** Markdown file

---

#### 2.3 Lead Source Taxonomy
**Purpose:** Standardized source field list eliminating variations

**Niche Customization Required:**
- Include niche-specific channels (job boards for recruiting, referral networks for agencies)
- Use niche terminology

**Structure:**
```markdown
# [Niche] Lead Source Taxonomy

## Why Standardization Matters
[AI and reporting accuracy impact]

## Primary Source Categories

### Inbound
| Source Value | Definition | Examples |
|--------------|------------|----------|
| website_form | Direct form submission | Contact page, demo request |
| [niche_channel] | | |

### Outbound
| Source Value | Definition | Examples |
|--------------|------------|----------|
| cold_email | Outbound email campaign | Sequence responses |
| linkedin_outbound | LinkedIn DM outreach | Connection accepts |

### Referral
[Partner, client, network sources]

### Paid
[Ad platform sources]

## Implementation Rules
- No free text in source field
- Use picklist only
- Map legacy sources to new taxonomy

## Source-to-Campaign Mapping
[How to connect sources to specific campaigns]
```

**Length:** 1,000-1,500 words
**Format:** Markdown file

---

#### 2.4 Structured Notes Template
**Purpose:** 6-field format for deal notes that AI can process

**Niche Customization Required:**
- Adjust fields to niche-specific decision factors
- Use niche terminology

**Structure:**
```markdown
# [Niche] Structured Notes Template

## Why Structure Matters
[AI accuracy: 95% with structure, 40% without]

## The 6-Field Template

### Field 1: Pain Points
**What to capture:** Specific operational struggles they've described
**Example:** "Losing candidates between application and interview scheduling, manual data entry taking 2 hours daily"

### Field 2: Desired Outcomes
**What to capture:** What success looks like to them
**Example:** "Reduce time-to-fill by 30%, eliminate manual ATS updates"

### Field 3: Timeline
**What to capture:** When they want to start, any deadlines
**Example:** "Q2 implementation, board presentation in June"

### Field 4: Decision Process
**What to capture:** Who decides, what approvals needed
**Example:** "CEO approves, needs CFO sign-off on anything over $20K"

### Field 5: Budget Insights
**What to capture:** Range, flexibility, approval thresholds
**Example:** "$15-25K range, prefers monthly payment"

### Field 6: Obstacles
**What to capture:** What could prevent the deal
**Example:** "Previous automation project failed, team skeptical of new tools"

## Usage Rules
- Update after every interaction
- Use bullet points within fields
- No freeform notes outside structure
```

**Length:** 1,000-1,500 words
**Format:** Markdown file

---

#### 2.5 Qualification Scoring Matrix
**Purpose:** ICP definition and scoring model for lead prioritization

**Niche Customization Required:**
- Define niche-specific ICP criteria
- Adjust scoring weights to niche priorities
- Use niche revenue/volume thresholds

**Structure:**
```markdown
# [Niche] Qualification Scoring Matrix

## Ideal Customer Profile Definition

### Who You Want
| Criteria | Ideal | Acceptable | Disqualifying |
|----------|-------|------------|---------------|
| Company Type | [Niche-specific] | | |
| Revenue/Size | $[X]-$[Y] monthly | | |
| Team Size | [X]-[Y] employees | | |
| Geography | [Regions] | | |
| Tech Stack | [Platforms] | | |

### Who You Don't Want
[Explicit disqualifiers]

## Scoring Model

### Basic Qualification (Hard Filters)
| Criterion | Pass | Fail |
|-----------|------|------|
| Company size | [X]+ employees | <[X] |
| Revenue indication | $[X]+ monthly | No signal |
| Timeframe | <90 days | >90 days |
| Role | Decision-maker | Individual contributor |

### Advanced Qualification (1-5 Scoring)
| Criterion | Weight | 5 (Ideal) | 3 (Acceptable) | 1 (Poor) |
|-----------|--------|-----------|----------------|----------|
| Tech stack maturity | 20% | Uses [tools] | Basic tools | No systems |
| Volume/scale | 25% | [X]+ per month | [Y]-[X] | <[Y] |
| Pain point urgency | 20% | Acute, named | Aware | Vague |
| Budget clarity | 15% | Defined range | "Flexible" | Unknown |
| Decision timeline | 20% | This quarter | This half | "Someday" |

## Tier Thresholds
- **Tier A (Score 4.0+):** Immediate outreach, high priority
- **Tier B (Score 2.5-3.9):** Nurture sequence, review for promotion
- **Tier C (Score <2.5):** Low-touch automation only

## Tier Handling Rules
[What happens to each tier]
```

**Length:** 1,500-2,000 words
**Format:** Markdown file

---

#### 2.6 SOP Master Template
**Purpose:** 9-section SOP structure for both humans and AI

**Niche Customization Required:**
- Example SOP should be niche-relevant
- Use niche terminology in example

**Structure:**
```markdown
# [Niche] SOP Master Template

## Why This Structure Matters
[Human clarity + AI readability]

## The 9-Section Template

### Section 1: Title
[Clear, action-oriented name]
Example: "Processing a New [Lead/Candidate/Inquiry]"

### Section 2: Purpose
[Why this SOP exists, what outcome it guarantees]

### Section 3: Scope
[Who uses this, in what situations]

### Section 4: Required Tools
[List of systems involved - CRM, PM tool, communication platform]

### Section 5: Definitions
[Standardized terms to prevent misinterpretation]

### Section 6: Preconditions
[What must be true before starting]

### Section 7: Step-by-Step Procedure
[Numbered action steps in clean format]

### Section 8: Output
[What must be true at the end]

### Section 9: Related SOPs
[Links to connected processes]

## Example SOP: [Niche-Specific Process]
[Complete example using all 9 sections]
```

**Length:** 1,500-2,000 words
**Format:** Markdown file

---

### Category 3: Automation Blueprints

#### 3.1 Lead Capture Automation Blueprint
**Purpose:** Workflow logic for auto-creating contacts from any channel

**Niche Customization Required:**
- List niche-specific intake channels
- Reference niche-common form tools and platforms
- Use niche terminology

**Structure:**
```markdown
# [Niche] Lead Capture Automation Blueprint

## Purpose
Ensure every [lead/candidate/inquiry] from any channel enters the CRM automatically with zero human steps.

## Trigger Points
| Channel | Trigger | Data Available |
|---------|---------|----------------|
| Website form | Form submission | Name, email, company, message |
| LinkedIn | Connection accept / DM | Name, profile URL |
| [Niche channel] | [Trigger] | [Data] |

## Workflow Architecture

### Step 1: Webhook/Trigger Setup
```
Trigger: New form submission / New message / New [niche event]
Platform: [Form tool] / [Platform] / [Niche tool]
Webhook URL: [CRM or n8n endpoint]
```

### Step 2: Data Normalization
```
Input: Raw form data
Actions:
- Trim whitespace from all text fields
- Standardize phone format to E.164
- Standardize country codes
- Extract company domain from email
- Clean name formatting (proper case)
Output: Normalized lead object
```

### Step 3: Duplicate Check
```
Input: Normalized lead object
Actions:
- Query CRM for matching email
- Query CRM for matching phone
- Query CRM for matching LinkedIn URL
Decision:
- If match found: Update existing record, log as returning lead
- If no match: Proceed to creation
Output: Deduplicated lead object with match status
```

### Step 4: Enrichment (Optional)
```
Input: Lead object with email/LinkedIn
Actions:
- Call enrichment API (Apollo, Clearbit, LinkedIn)
- Extract: Company size, industry, role seniority, tech stack
- Confidence score for enriched data
Output: Enriched lead object
```

### Step 5: CRM Record Creation
```
Input: Enriched lead object
Actions:
- Create contact in CRM
- Apply source tag
- Set lead owner based on routing rules
- Create initial task for follow-up
Output: CRM record ID
```

### Step 6: Notification
```
Input: CRM record ID, lead data
Actions:
- Send Slack notification to assigned owner
- Include: Name, company, source, initial message
- Include: CRM link for quick access
Output: Notification sent confirmation
```

## Error Handling
[What happens when steps fail]

## Testing Protocol
[How to verify the workflow works]
```

**Length:** 1,500-2,000 words
**Format:** Markdown file

---

#### 3.2 AI Qualification Flow Blueprint
**Purpose:** n8n workflow design for AI-powered lead scoring

**Niche Customization Required:**
- Qualification criteria should match niche ICP
- Prompt template should use niche terminology

**Structure:**
```markdown
# [Niche] AI Qualification Flow Blueprint

## Purpose
Automatically score and tier every inbound [lead/candidate] using AI analysis against documented ICP criteria.

## Workflow Architecture

### Step 1: Trigger
```
Event: New lead created in CRM
OR: Lead data updated with new information
Webhook: CRM webhook to n8n
```

### Step 2: Data Fetch
```
Input: Lead/Contact ID
Actions:
- Fetch full contact record from CRM
- Fetch associated company data
- Fetch any form submission data
- Fetch enrichment data if available
Output: Complete lead data object
```

### Step 3: Data Preparation
```
Input: Lead data object
Actions:
- Format data for AI prompt
- Include all relevant fields
- Structure as JSON for consistent parsing
Output: Formatted prompt payload
```

### Step 4: AI Analysis
```
Input: Formatted prompt payload + ICP rules
Model: Claude or GPT-4
Prompt: [See AI Qualification Prompt in Prompt Library]
Expected Output:
{
  "tier": "A|B|C",
  "score": 0-5,
  "strengths": ["strength1", "strength2"],
  "weaknesses": ["weakness1", "weakness2"],
  "recommended_next_step": "action",
  "suggested_offer": "offer type",
  "reasoning": "brief explanation"
}
```

### Step 5: CRM Update
```
Input: AI analysis output
Actions:
- Update qualification_tier field
- Update qualification_score field
- Update AI_notes field with reasoning
- Update urgency_level based on analysis
Output: Updated CRM record
```

### Step 6: Routing
```
Input: Qualification tier
Actions:
- If Tier A: Notify sales immediately via Slack, create high-priority task
- If Tier B: Add to nurture sequence, suggest review
- If Tier C: Mark as low priority, add to passive automation
Output: Routing confirmation
```

### Step 7: Logging
```
Input: Full workflow execution data
Actions:
- Log AI prompt and response
- Log tier decision
- Log routing action
- Store in audit table for review
Output: Audit log entry
```

## Error Handling
[Fallback for AI failures, CRM errors]

## Testing Protocol
[Sample leads to run through system]
```

**Length:** 1,500-2,000 words
**Format:** Markdown file

---

#### 3.3 Follow-Up Engine Blueprint
**Purpose:** Automation for "no activity" triggers with AI-generated follow-ups

**Niche Customization Required:**
- Follow-up timing should match niche sales cycle
- Tone and messaging should fit niche communication style

**Structure:**
```markdown
# [Niche] Follow-Up Engine Blueprint

## Purpose
Automatically generate and send personalized follow-ups when [deals/opportunities] go inactive, using AI to maintain human-quality communication.

## Workflow Architecture

### Step 1: Trigger
```
Event: Daily scheduled check (9 AM)
OR: Deal last_activity_date exceeds threshold
Thresholds by stage:
- Contacted: 2 days no response
- Qualified: 3 days no response
- Discovery Booked: 1 day before meeting
- Proposal Sent: 4 days no response
- Negotiation: 5 days no response
```

### Step 2: Deal Fetch
```
Actions:
- Query CRM for deals matching inactivity criteria
- Exclude: Closed Won, Closed Lost, On Hold
- Include: Contact context, deal notes, last message sent
Output: List of deals requiring follow-up
```

### Step 3: Context Assembly
```
Input: Deal data
Actions:
- Fetch full contact record
- Fetch conversation history
- Fetch deal notes (structured format)
- Determine follow-up number (1st, 2nd, 3rd, etc.)
Output: Complete context for AI
```

### Step 4: AI Follow-Up Generation
```
Input: Context + stage + follow-up number
Model: Claude or GPT-4
Prompt: [See Follow-Up Generation Prompt in Prompt Library]
Expected Output:
{
  "subject": "subject line if email",
  "message": "follow-up message",
  "tone": "friendly|urgent|value-add",
  "channel": "email|linkedin|sms",
  "next_action_suggestion": "what to do if no response"
}
```

### Step 5: Human Review Gate (Optional)
```
Input: Generated follow-up
Actions:
- Send to Slack for approval
- Include: One-click approve, edit, or skip
- Timeout: Auto-send after 2 hours if no response
Output: Approved message
```

### Step 6: Send
```
Input: Approved message
Actions:
- Send via appropriate channel
- Log in CRM activity timeline
- Update last_activity_date
- Schedule next follow-up check
Output: Send confirmation
```

### Step 7: CRM Update
```
Input: Send confirmation
Actions:
- Log follow-up in deal timeline
- Update follow-up count
- If 5th follow-up with no response: Flag for manual review
Output: Updated deal record
```

## Tone Variations by Stage
[How messaging changes based on pipeline position]

## Testing Protocol
[Sample deals to test follow-up generation]
```

**Length:** 1,500-2,000 words
**Format:** Markdown file

---

#### 3.4 Stalled Deal Detector Blueprint
**Purpose:** Daily pipeline scan for deals with no movement

**Niche Customization Required:**
- Stagnation thresholds should match niche sales cycle
- Risk factors should reflect niche-specific deal killers

**Structure:**
```markdown
# [Niche] Stalled Deal Detector Blueprint

## Purpose
Automatically identify [deals/opportunities] at risk of dying silently and alert the team before it's too late.

## Workflow Architecture

### Step 1: Trigger
```
Event: Daily scheduled scan (8 AM)
Frequency: Every business day
```

### Step 2: Pipeline Fetch
```
Actions:
- Query all active deals (not Closed Won/Lost)
- Include: Stage, last activity date, deal value, owner
- Exclude: Deals on intentional hold
Output: Full active pipeline
```

### Step 3: Stagnation Analysis
```
Input: Pipeline deals
Stagnation Thresholds:
| Stage | Days Without Activity | Risk Level |
|-------|----------------------|------------|
| New Lead | 3+ days | Medium |
| Contacted | 5+ days | High |
| Qualified | 7+ days | High |
| Discovery Booked | N/A (scheduled) | Low |
| Proposal Sent | 7+ days | Critical |
| Negotiation | 10+ days | Critical |

Actions:
- Flag deals exceeding thresholds
- Calculate days stagnant
- Assign risk level
Output: Stagnant deals list with risk levels
```

### Step 4: AI Risk Assessment
```
Input: Stagnant deal + context
Model: Claude or GPT-4
Prompt: [See Risk Detection Prompt in Prompt Library]
Expected Output:
{
  "risk_score": 1-10,
  "likely_cause": "reason for stagnation",
  "recommended_action": "specific next step",
  "save_probability": "high|medium|low",
  "suggested_message": "outreach template"
}
```

### Step 5: Alert Generation
```
Input: Risk assessments
Actions:
- Group by owner
- Sort by risk level (Critical first)
- Format digest with deal links
Output: Owner-specific alert digest
```

### Step 6: Notification
```
Input: Alert digests
Actions:
- Send Slack DM to each owner with their stalled deals
- Send summary to sales manager
- Include: Deal name, days stagnant, risk level, recommended action
Output: Notifications sent
```

### Step 7: Tracking
```
Input: Stalled deals identified
Actions:
- Log in tracking table
- Compare to previous day (new stalls vs. continuing)
- Track resolution rate
Output: Stall tracking updated
```

## Escalation Rules
[What happens if deals stay stalled]

## Testing Protocol
[Create test stalled deals]
```

**Length:** 1,500-2,000 words
**Format:** Markdown file

---

#### 3.5 Meeting Intelligence Blueprint
**Purpose:** Pre-meeting briefing and post-meeting note extraction

**Niche Customization Required:**
- Briefing should include niche-relevant context
- Questions and objection predictions should match niche patterns

**Structure:**
```markdown
# [Niche] Meeting Intelligence Blueprint

## Purpose
Automatically prepare for every meeting with AI-generated briefings and extract structured notes after, eliminating manual prep and note-taking.

## Part 1: Pre-Meeting Briefing

### Trigger
```
Event: Calendar event with associated CRM contact
Timing: 30 minutes before meeting start
```

### Workflow
```
Step 1: Fetch meeting context
- Calendar event details
- Associated contact from CRM
- Associated deal from CRM
- Full conversation history
- Structured notes

Step 2: AI briefing generation
Input: Full context
Prompt: [See Meeting Prep Prompt in Prompt Library]
Output:
{
  "contact_summary": "who they are, role, company",
  "deal_summary": "stage, value, history",
  "pain_points": ["identified struggles"],
  "desired_outcomes": ["what they want"],
  "recommended_questions": ["questions to ask"],
  "predicted_objections": ["likely pushback"],
  "talking_points": ["key points to cover"],
  "warning_flags": ["things to be careful about"]
}

Step 3: Deliver briefing
- Send to meeting organizer via Slack/email
- Include: 2-minute readable summary
- Include: CRM link for full context
```

## Part 2: Post-Meeting Note Extraction

### Trigger
```
Event: Meeting recording available
OR: Manual trigger after meeting
```

### Workflow
```
Step 1: Fetch recording/transcript
- Download from Zoom/Gong/Fireflies
- Or accept manual notes input

Step 2: AI extraction
Input: Transcript or notes
Prompt: [See Post-Meeting Prompt in Prompt Library]
Output:
{
  "meeting_summary": "what was discussed",
  "pain_points_updated": ["new or confirmed pain points"],
  "desired_outcomes_updated": ["refined outcomes"],
  "timeline_updated": "new timeline info",
  "decision_process_updated": "new stakeholder info",
  "budget_updated": "new budget info",
  "obstacles_updated": ["new or confirmed blockers"],
  "action_items": [{"task": "", "owner": "", "due": ""}],
  "next_step": "immediate next action",
  "stage_recommendation": "should deal move stages?"
}

Step 3: CRM update
- Update structured notes fields
- Create tasks from action items
- Update deal stage if recommended
- Log meeting summary in timeline

Step 4: Confirmation
- Send summary to meeting organizer
- Confirm CRM updates made
```

## Testing Protocol
[Sample meeting transcripts to process]
```

**Length:** 2,000-2,500 words
**Format:** Markdown file

---

### Category 4: AI Prompt Library

#### 4.1 Lead Qualification Prompt
**Niche Customization Required:**
- ICP criteria embedded in prompt
- Niche terminology used throughout

**Structure:**
```markdown
# [Niche] Lead Qualification Prompt

## Prompt Template

```
You are a lead qualification specialist for a [niche] operations consultancy.

Analyze the following lead data and score against our ICP criteria.

## Lead Data
{lead_data_json}

## ICP Criteria

### Basic Qualifiers (Pass/Fail)
- Company type: [niche-specific]
- Minimum revenue indication: $[X] monthly
- Decision-maker role: [titles]
- Timeframe: Within 90 days
- Geography: [regions]

### Advanced Scoring (1-5 each)
- Tech stack maturity (weight: 20%)
- Volume/scale (weight: 25%)
- Pain point urgency (weight: 20%)
- Budget clarity (weight: 15%)
- Decision timeline (weight: 20%)

## Output Format
Return ONLY valid JSON:
{
  "tier": "A|B|C",
  "score": [0-5 weighted average],
  "basic_qualifiers_passed": true|false,
  "strengths": ["strength1", "strength2"],
  "weaknesses": ["weakness1", "weakness2"],
  "recommended_next_step": "specific action",
  "suggested_offer": "which service/resource fits",
  "reasoning": "1-2 sentence explanation"
}

## Tier Thresholds
- Tier A: Score 4.0+ AND all basic qualifiers passed
- Tier B: Score 2.5-3.9 OR 1 basic qualifier failed
- Tier C: Score <2.5 OR 2+ basic qualifiers failed
```

## Usage Notes
[When to call, expected response time, error handling]
```

**Length:** 800-1,000 words
**Format:** Markdown file

---

#### 4.2 Follow-Up Generation Prompt
**Niche Customization Required:**
- Tone and style should match niche communication norms
- Value propositions should be niche-relevant

**Structure:**
```markdown
# [Niche] Follow-Up Generation Prompt

## Prompt Template

```
You are writing a follow-up message for a [niche] operations consultancy.

## Context
Contact: {contact_name}
Company: {company_name}
Role: {role}
Deal Stage: {stage}
Days Since Last Contact: {days}
Follow-Up Number: {follow_up_number}
Last Message Sent: {last_message}
Deal Notes: {structured_notes}
Conversation History: {history}

## Tone Guidelines
- Direct but not aggressive
- Provide value, not just "checking in"
- Match the urgency to the deal stage
- For follow-up #1-2: Friendly, value-focused
- For follow-up #3-4: More direct, create urgency
- For follow-up #5+: Final attempt, clear ask

## Output Format
Return ONLY valid JSON:
{
  "subject": "email subject line (if email)",
  "message": "the follow-up message (3-5 sentences max)",
  "tone": "friendly|value-add|urgent|final",
  "channel_recommendation": "email|linkedin|phone",
  "value_angle": "what value this message provides",
  "next_action_if_no_response": "what to do next"
}

## Rules
- Never say "just checking in" or "touching base"
- Always provide a reason for reaching out
- Include a specific, easy-to-answer question
- Keep under 100 words
- No links in first 2 follow-ups
```

## Usage Notes
[Tone variations, stage-specific adjustments]
```

**Length:** 800-1,000 words
**Format:** Markdown file

---

#### 4.3 Meeting Prep Prompt
**Niche Customization Required:**
- Questions should address niche-specific concerns
- Objections should reflect niche-typical pushback

**Structure:**
```markdown
# [Niche] Meeting Prep Prompt

## Prompt Template

```
You are preparing a meeting briefing for a [niche] operations consultant.

## Meeting Context
Contact: {contact_name}
Company: {company_name}
Role: {role}
Meeting Type: {meeting_type}
Deal Stage: {stage}
Deal Value: {value}

## Contact & Deal History
Structured Notes: {structured_notes}
Conversation History: {history}
Previous Meetings: {previous_meetings}

## Generate Briefing
Create a 2-minute readable briefing covering:

1. **Contact Summary** (2 sentences)
Who they are, their role, what their company does

2. **Deal Summary** (2 sentences)
Current stage, value, how long in pipeline

3. **Known Pain Points** (bullet list)
What struggles have they expressed?

4. **Desired Outcomes** (bullet list)
What do they want to achieve?

5. **Recommended Questions** (5 questions)
What should we ask to move this forward?

6. **Predicted Objections** (3 objections with responses)
What pushback might we get and how to handle it?

7. **Key Talking Points** (3-5 bullets)
What must we communicate in this meeting?

8. **Warning Flags** (if any)
Anything to be careful about?

## Output Format
Return as structured markdown, easily scannable.
```

## Usage Notes
[Timing, delivery format]
```

**Length:** 800-1,000 words
**Format:** Markdown file

---

#### 4.4 Post-Meeting Notes Prompt
**Niche Customization Required:**
- Fields should match niche deal structure
- Stage recommendations should follow niche pipeline

**Structure:**
```markdown
# [Niche] Post-Meeting Notes Prompt

## Prompt Template

```
You are extracting structured notes from a meeting transcript for a [niche] operations consultancy.

## Meeting Details
Contact: {contact_name}
Company: {company_name}
Meeting Type: {meeting_type}
Current Deal Stage: {stage}

## Transcript/Notes
{transcript_or_notes}

## Extract Information
Parse the meeting content and extract:

## Output Format
Return ONLY valid JSON:
{
  "meeting_summary": "2-3 sentence overview of what was discussed",
  "pain_points": ["list of pain points mentioned or confirmed"],
  "desired_outcomes": ["list of outcomes they want"],
  "timeline": "any timeline information discussed",
  "decision_process": "who decides, what approvals needed",
  "budget_insights": "any budget information shared",
  "obstacles": ["blockers or concerns raised"],
  "action_items": [
    {"task": "description", "owner": "us|them", "due": "timeframe"}
  ],
  "next_step": "immediate next action required",
  "stage_recommendation": {
    "current": "{stage}",
    "recommended": "stage name",
    "reason": "why move or stay"
  },
  "follow_up_date": "when to follow up",
  "key_quotes": ["important verbatim quotes to remember"]
}
```

## Usage Notes
[Transcript format requirements, accuracy expectations]
```

**Length:** 800-1,000 words
**Format:** Markdown file

---

#### 4.5 Pipeline Risk Detection Prompt
**Niche Customization Required:**
- Risk factors should reflect niche-specific deal killers
- Save strategies should match niche sales approach

**Structure:**
```markdown
# [Niche] Pipeline Risk Detection Prompt

## Prompt Template

```
You are analyzing a stalled deal for a [niche] operations consultancy.

## Deal Data
Contact: {contact_name}
Company: {company_name}
Deal Value: {value}
Current Stage: {stage}
Days in Stage: {days_in_stage}
Days Since Last Activity: {days_inactive}
Total Days in Pipeline: {total_days}

## Deal Context
Structured Notes: {structured_notes}
Last 5 Activities: {activities}
Follow-Up History: {follow_ups_sent}

## Analyze Risk
Evaluate this deal's health and likelihood of closing.

## Output Format
Return ONLY valid JSON:
{
  "risk_score": [1-10, where 10 is highest risk],
  "risk_level": "low|medium|high|critical",
  "likely_cause": "most probable reason for stagnation",
  "warning_signs": ["specific indicators of trouble"],
  "save_probability": "high|medium|low",
  "recommended_action": "specific next step to save this deal",
  "suggested_message": "outreach message to re-engage",
  "escalation_needed": true|false,
  "if_no_response": "what to do if action fails"
}

## Risk Factors to Consider
- Time in stage vs. average for stage
- Response rate to previous outreach
- Stakeholder engagement level
- Budget/timeline clarity
- Competitive signals
- Champion strength
```

## Usage Notes
[When to trigger, escalation thresholds]
```

**Length:** 800-1,000 words
**Format:** Markdown file

---

#### 4.6 Client Update Generator Prompt
**Niche Customization Required:**
- Update format should match niche client expectations
- Metrics should reflect niche-relevant KPIs

**Structure:**
```markdown
# [Niche] Client Update Generator Prompt

## Prompt Template

```
You are generating a client update for a [niche] operations consultancy.

## Client Context
Client: {client_name}
Project: {project_name}
Project Stage: {stage}
Start Date: {start_date}
Update Frequency: {frequency}

## Data Sources
Project Tasks: {tasks_status}
Milestones: {milestones}
Recent Activity: {activity_log}
Metrics: {metrics_data}
Issues: {issues_log}

## Generate Update
Create a professional client update covering:

1. **Progress Summary** (2-3 sentences)
What was accomplished since last update?

2. **Key Metrics** (if applicable)
Relevant numbers showing progress

3. **Completed Items** (bullet list)
What got done?

4. **In Progress** (bullet list)
What's currently being worked on?

5. **Upcoming** (bullet list)
What's next on the roadmap?

6. **Issues/Blockers** (if any)
Anything requiring client attention?

7. **Next Steps** (2-3 items)
Immediate next actions

## Output Format
Return as formatted email-ready text, professional but conversational tone.

## Rules
- Keep under 300 words
- Lead with wins
- Be specific about progress
- Flag blockers early
- End with clear next steps
```

## Usage Notes
[Frequency, approval workflow]
```

**Length:** 800-1,000 words
**Format:** Markdown file

---

### Category 5: Implementation Resources

#### 5.1 120-Day Implementation Roadmap
**Purpose:** Phase-by-phase execution plan for full system rebuild

**Niche Customization Required:**
- Phases should address niche-specific priorities
- Timeline should match niche operational patterns

**Structure:**
```markdown
# [Niche] 120-Day Implementation Roadmap

## Overview
Systems collapse not because they're bad, but because they're implemented in the wrong order.

This is the order.

## Phase 1: Stabilization (Days 1-30)

### Week 1-2: Map Reality
- [ ] Identify every intake point
- [ ] Identify every tool in use
- [ ] Document actual workflows (not fantasy versions)
- [ ] Write first "state-of-systems" memo

### Week 3-4: Standardize Foundations
- [ ] Clean CRM field naming conventions
- [ ] Create required fields for deals
- [ ] Define mandatory contact fields
- [ ] Build minimum viable lead capture (auto-create from every source)

### Phase 1 Output
- Stable data
- No more leaks
- No missing leads
- Clean raw material for automation

## Phase 2: Acceleration (Days 31-60)

### Week 5-6: Build Core Automations
- [ ] Lead capture automation (all channels → CRM)
- [ ] Basic follow-up sequences
- [ ] Stage-based notifications

### Week 7-8: Add Intelligence Layer
- [ ] AI qualification scoring
- [ ] Stalled deal detection
- [ ] Basic reporting automation

### Phase 2 Output
- Automated lead flow
- AI-assisted qualification
- Proactive pipeline monitoring

## Phase 3: Intelligence (Days 61-90)

### Week 9-10: Meeting Intelligence
- [ ] Pre-meeting briefing automation
- [ ] Post-meeting note extraction
- [ ] CRM auto-updates from meetings

### Week 11-12: Reporting Layer
- [ ] Daily pipeline digest
- [ ] Weekly forecast automation
- [ ] Risk and opportunity alerts

### Phase 3 Output
- AI-powered meeting prep
- Automated reporting
- Predictive pipeline insights

## Phase 4: Optimization (Days 91-120)

### Week 13-14: Refinement
- [ ] Tune AI prompts based on results
- [ ] Adjust thresholds and triggers
- [ ] Add edge case handling

### Week 15-16: Scale and Document
- [ ] Document all workflows
- [ ] Train team on new systems
- [ ] Set up monitoring and maintenance

### Phase 4 Output
- Refined, tested system
- Team adoption complete
- Sustainable operations

## Success Metrics by Phase
[What to measure at each checkpoint]
```

**Length:** 2,000-2,500 words
**Format:** Markdown file

---

#### 5.2 CRM Cleanup Checklist
**Purpose:** Step-by-step process to clean existing CRM data

**Niche Customization Required:**
- Field cleanup should address niche-specific data issues
- Duplicate rules should match niche contact patterns

**Structure:**
```markdown
# [Niche] CRM Cleanup Checklist

## Before You Start
- [ ] Export full CRM backup
- [ ] Document current field structure
- [ ] Identify primary user for questions

## Phase 1: Field Standardization

### Contact Fields
- [ ] Audit current field list
- [ ] Map to new field architecture
- [ ] Identify fields to merge
- [ ] Identify fields to deprecate
- [ ] Create migration mapping

### Deal Fields
- [ ] Audit current field list
- [ ] Map to new field architecture
- [ ] Standardize stage names
- [ ] Create required field rules

## Phase 2: Data Cleanup

### Duplicate Removal
- [ ] Run duplicate detection on email
- [ ] Run duplicate detection on phone
- [ ] Run duplicate detection on company
- [ ] Merge duplicates (keep most complete record)
- [ ] Document merge decisions

### Stage Cleanup
- [ ] Filter deals with no activity >30 days
- [ ] Review and close dead deals
- [ ] Update stagnant deal stages
- [ ] Document pipeline health baseline

### Field Population
- [ ] Identify records with missing required fields
- [ ] Bulk enrich where possible
- [ ] Flag records requiring manual completion

## Phase 3: Structure Implementation

### New Fields
- [ ] Create new required fields
- [ ] Set up picklists
- [ ] Configure validation rules
- [ ] Test field behavior

### Pipeline Rebuild
- [ ] Create new pipeline stages
- [ ] Set required fields per stage
- [ ] Configure stage automation triggers
- [ ] Migrate deals to new pipeline

## Phase 4: Validation

### Data Quality Check
- [ ] Run duplicate check again
- [ ] Verify required fields populated
- [ ] Test pipeline stage movement
- [ ] Confirm automation triggers fire

## Estimated Time
[Hours per phase based on record count]
```

**Length:** 1,500-2,000 words
**Format:** Markdown file

---

#### 5.3 Team Adoption Playbook
**Purpose:** How to get the team to actually use new systems

**Niche Customization Required:**
- Roles should match niche team structure
- Training should address niche-specific workflows

**Structure:**
```markdown
# [Niche] Team Adoption Playbook

## Why Teams Resist New Systems
[Common resistance patterns and root causes]

## The 3 Conditions for Adoption
1. The new structure makes their job easier
2. The expectations are clear
3. The old escape paths no longer exist

## Phase 1: Preparation

### Define Ownership
| System Component | Owner | Backup |
|-----------------|-------|--------|
| CRM data quality | | |
| Pipeline hygiene | | |
| Automation maintenance | | |
| Reporting accuracy | | |

### Create Training Materials
- [ ] System overview (15 min video)
- [ ] Role-specific guides
- [ ] Quick reference cards
- [ ] FAQ document

## Phase 2: Rollout

### Week 1: Introduction
- [ ] All-hands system overview
- [ ] Role-specific training sessions
- [ ] Q&A sessions

### Week 2: Shadowed Usage
- [ ] Team uses new system with support
- [ ] Daily check-ins for questions
- [ ] Document common issues

### Week 3: Independent Usage
- [ ] Team uses system independently
- [ ] Spot-check compliance
- [ ] Address deviations immediately

### Week 4: Enforcement
- [ ] Close old system access
- [ ] Require new system for all workflows
- [ ] Celebrate early wins

## Phase 3: Maintenance

### Weekly
- [ ] Review compliance metrics
- [ ] Address training gaps
- [ ] Collect feedback

### Monthly
- [ ] System health review
- [ ] Process improvement suggestions
- [ ] Recognition for best adopters

## Compliance Metrics
[What to track to measure adoption]

## Common Resistance Patterns
[How to handle specific objections]
```

**Length:** 1,500-2,000 words
**Format:** Markdown file

---

#### 5.4 Automation Testing Protocol
**Purpose:** How to QA workflows before going live

**Niche Customization Required:**
- Test scenarios should match niche lead/deal patterns
- Edge cases should reflect niche-specific situations

**Structure:**
```markdown
# [Niche] Automation Testing Protocol

## Overview
Every automation must be tested with real-world scenarios before going live.

## Testing Requirements

### Minimum Test Volume
- Lead capture: 40 test leads
- Qualification: 20 leads across all tiers
- Follow-up: 10 deals at each stage
- Pipeline detection: 15 stalled deals
- Meeting intelligence: 5 test meetings

## Test Scenario Library

### Lead Capture Tests
| Test | Input | Expected Output | Pass/Fail |
|------|-------|-----------------|-----------|
| Basic form submission | Name, email, company | CRM record created, owner assigned | |
| Duplicate lead | Existing email | Record updated, not duplicated | |
| Incomplete data | Name only | Error logged, partial record flagged | |
| [Niche-specific channel] | [Input] | [Output] | |

### Qualification Tests
| Test | Lead Profile | Expected Tier | Pass/Fail |
|------|--------------|---------------|-----------|
| Perfect fit | All criteria match | A | |
| Partial fit | 3/5 criteria match | B | |
| Poor fit | 1/5 criteria match | C | |
| Disqualified | Hard filter fail | C + flag | |

### Follow-Up Tests
[Stage-specific test scenarios]

### Pipeline Detection Tests
[Stagnation scenario tests]

### Meeting Intelligence Tests
[Briefing and extraction tests]

## Testing Process

### Step 1: Create Test Data
- Use realistic but fake data
- Cover all scenarios
- Include edge cases

### Step 2: Execute Tests
- Run each scenario
- Document results
- Screenshot outputs

### Step 3: Validate Results
- Compare actual vs. expected
- Identify failures
- Document bugs

### Step 4: Fix and Retest
- Address failures
- Rerun failed tests
- Confirm fixes

### Step 5: Sign-Off
- All tests passing
- Edge cases handled
- Documentation complete

## Go-Live Checklist
[Final verification before production]
```

**Length:** 1,500-2,000 words
**Format:** Markdown file

---

## Output Structure

### Folder Organization

```
[Niche]_Operations_Overhaul_Kit/
├── README.md (overview and contents list)
├── 01_Diagnostics/
│   ├── Pipeline_Drop_Off_Map.md
│   ├── CRM_Integrity_Test.md
│   ├── Latency_Friction_Blueprint.md
│   ├── Workload_Jam_Checklist.md
│   ├── Infrastructure_Blind_Spot_Map.md
│   └── AI_Readiness_Scorecard.md
├── 02_Architecture_Templates/
│   ├── CRM_Field_Architecture.md
│   ├── Pipeline_Stage_Blueprint.md
│   ├── Lead_Source_Taxonomy.md
│   ├── Structured_Notes_Template.md
│   ├── Qualification_Scoring_Matrix.md
│   └── SOP_Master_Template.md
├── 03_Automation_Blueprints/
│   ├── Lead_Capture_Automation.md
│   ├── AI_Qualification_Flow.md
│   ├── Follow_Up_Engine.md
│   ├── Stalled_Deal_Detector.md
│   └── Meeting_Intelligence.md
├── 04_AI_Prompt_Library/
│   ├── Lead_Qualification_Prompt.md
│   ├── Follow_Up_Generation_Prompt.md
│   ├── Meeting_Prep_Prompt.md
│   ├── Post_Meeting_Notes_Prompt.md
│   ├── Pipeline_Risk_Detection_Prompt.md
│   └── Client_Update_Generator_Prompt.md
└── 05_Implementation/
    ├── 120_Day_Roadmap.md
    ├── CRM_Cleanup_Checklist.md
    ├── Team_Adoption_Playbook.md
    └── Automation_Testing_Protocol.md
```

### README.md Template

```markdown
# [Niche] Operations Overhaul Kit

## What's Inside

This kit contains everything you need to diagnose, fix, and future-proof your operational infrastructure.

**Total Value: $22,000+**

### Diagnostic Tools ($3,050 value)
Self-assessment resources to identify exactly where your systems leak.

| Resource | Purpose | Time to Complete |
|----------|---------|------------------|
| Pipeline Drop-Off Map | Find where [leads/candidates] disappear | 15 minutes |
| CRM Integrity Test | Audit your data quality | 5 minutes |
| Latency Friction Blueprint | Identify response time delays | 10 minutes |
| Workload Jam Checklist | Detect task bottlenecks | 10 minutes |
| Infrastructure Blind Spot Map | Comprehensive 6-system audit | 30 minutes |
| AI Readiness Scorecard | Assess system readiness for AI | 5 minutes |

### Architecture Templates ($4,450 value)
Plug-and-play system designs you can implement immediately.

| Template | Purpose |
|----------|---------|
| CRM Field Architecture | Complete field structure for [your CRM] |
| Pipeline Stage Blueprint | 9-stage pipeline with automation triggers |
| Lead Source Taxonomy | Standardized source tracking |
| Structured Notes Template | AI-readable deal notes format |
| Qualification Scoring Matrix | ICP definition and scoring model |
| SOP Master Template | Process documentation structure |

### Automation Blueprints ($6,250 value)
Ready-to-build workflow designs for n8n, Make, or Zapier.

| Blueprint | Purpose |
|-----------|---------|
| Lead Capture Automation | Auto-create records from any channel |
| AI Qualification Flow | Automated lead scoring and routing |
| Follow-Up Engine | AI-generated personalized follow-ups |
| Stalled Deal Detector | Proactive pipeline health monitoring |
| Meeting Intelligence | Automated prep and note extraction |

### AI Prompt Library ($2,700 value)
Tested, production-ready prompts for your automation.

| Prompt | Purpose |
|--------|---------|
| Lead Qualification | Score and tier incoming leads |
| Follow-Up Generation | Create personalized outreach |
| Meeting Prep | Generate pre-meeting briefings |
| Post-Meeting Notes | Extract structured notes from transcripts |
| Pipeline Risk Detection | Identify deals at risk |
| Client Update Generator | Automate client communication |

### Implementation Resources ($3,300 value)
Step-by-step guides to execute the transformation.

| Resource | Purpose |
|----------|---------|
| 120-Day Roadmap | Phase-by-phase implementation plan |
| CRM Cleanup Checklist | Data cleaning process |
| Team Adoption Playbook | Getting your team to use new systems |
| Automation Testing Protocol | QA your workflows before launch |

## How to Use This Kit

1. **Start with diagnostics.** Run through the self-assessments to identify your specific problem areas.

2. **Prioritize by impact.** Focus on the highest-revenue-impact issues first.

3. **Use templates to fix.** Each diagnostic points to the relevant architecture template.

4. **Build automations.** Use the blueprints to implement fixes at scale.

5. **Follow the roadmap.** The 120-day plan keeps everything in the right order.

## Need Help?

This kit is designed for self-implementation. But if you want it done faster or with more precision, reply to the email where you received this.

We built these systems. We can build yours.

---

Built by NeoCyberAcquisition
[neocyberacquisition.com]
```

---

## Skill Execution Flow

### Step 1: Receive Niche Input
```
User: "Create a Dream 100 kit for recruiting agencies"
```

### Step 2: Conduct Research
- Run 5-8 web searches on niche
- Build internal terminology map
- Identify common tools, pain points, metrics

### Step 3: Generate Assets
- Create each asset using niche customization
- Apply terminology consistently
- Include niche-specific examples throughout

### Step 4: Create Folder Structure
- Build directory structure
- Create all files
- Generate README.md

### Step 5: Package and Deliver
- Move to outputs directory
- Present files to user
- Provide summary of contents

---

## Quality Standards

### Every Asset Must:
- [ ] Use niche terminology consistently
- [ ] Include niche-specific examples
- [ ] Reference niche-common tools
- [ ] Use niche-appropriate metrics and thresholds
- [ ] Follow NeoCyberAcquisition writing style (direct, no fluff, no em dashes)

### The Complete Kit Must:
- [ ] Contain all 25 deliverables
- [ ] Have consistent terminology across all files
- [ ] Include working cross-references between documents
- [ ] Have a complete, accurate README
- [ ] Feel overwhelming in its completeness

---

## Error Handling

### If Research Returns Limited Results:
- Use general B2B service business patterns
- Note areas where customization is limited
- Flag for user review

### If Niche is Too Broad:
- Ask user to specify sub-segment
- Provide examples of narrower niches

### If Niche is Outside Service Business Context:
- Explain kit is designed for service businesses
- Suggest alternative approach or decline gracefully

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | [Date] | Initial PRD |

---

## Appendix: Reference Files

The skill should load these reference files from the project knowledge:

1. `/mnt/project/NEOCYBERACQUISITION_KNOWLEDGE_PACK` - Company positioning and style guide
2. `/mnt/project/The_Agency_Systems_Blueprint__2_.pdf` - Full system architecture reference
3. `/mnt/project/Pipeline_Drop_Off_Map.pdf` - Diagnostic template reference
4. `/mnt/project/CRM_Integrity_Test.pdf` - Diagnostic template reference
5. `/mnt/project/Latency_Friction_Blueprint.pdf` - Diagnostic template reference
6. `/mnt/project/Workload_Jam_Checklist.pdf` - Diagnostic template reference
7. `/mnt/project/Agency_Infrastructure_Blind_Spot_Map.pdf` - Diagnostic template reference

These provide the foundational structure and language patterns to maintain consistency with existing NeoCyberAcquisition materials.
