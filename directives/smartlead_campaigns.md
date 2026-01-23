---
description: Create plain-text cold email campaigns via SmartLead with manual or AI-generated copy and global lead deduplication
triggers: ["create smartlead campaign", "send cold emails", "setup email outreach", "smartlead"]
inputs: Campaign name, CSV with leads, region, schedule (days + hours), email copy (manual or AI-generated)
outputs: Campaign ID, SmartLead dashboard URL, and updated global lead tracking sheet
---

# SmartLead Campaign Creation

## Purpose

Creates cold email campaigns in SmartLead using either user-provided copy or AI-generated copy. Campaigns are configured with:
- Plain text emails (no HTML, no tracking)
- Region-based timezone scheduling
- All available sender accounts
- CSV lead import with batching
- Customizable schedule (days + hours)
- **Global lead deduplication** - prevents the same lead from being contacted across multiple campaigns

## Copy Generation Modes

### Mode 1: Manual Copy (User-Provided)
User provides all email copy including subjects and bodies for each sequence step.

**Use when:**
- You have pre-written copy tested in previous campaigns
- You want full control over every word
- You're following a specific brand voice/compliance requirements

### Mode 2: AI-Generated Copy (Claude)
Claude generates email sequences based on campaign context and example campaigns.

**Use when:**
- You want to save time on copywriting
- You want variations based on proven patterns
- You're starting a new campaign type and want ideas

**Requires:**
- 2-3 example campaigns in `execution/templates/smartlead_example_campaigns.json`
- Campaign description, target audience, value proposition

## Workflow

### User Choice: Manual or AI Mode

**Step 1: Ask the user how they want to create copy**

```
"How would you like to create the email copy for this campaign?"

Options:
A) I'll provide the copy myself (Manual Mode)
B) Have Claude generate it based on campaign description (AI Mode)
```

### Manual Mode Workflow

1. **Collect campaign parameters:**
   - Campaign name
   - CSV path with leads
   - Region (for timezone)
   - Schedule days (e.g., Monday-Friday)
   - Schedule hours (start-end, e.g., 9-17)
   - Number of follow-up emails

2. **Collect email sequences:**
   - For each email (initial + follow-ups):
     - Subject line
     - Email body (plain text)
     - Delay in days

3. **Create campaign:**
   ```bash
   python3 execution/smartlead_create_campaign.py \
       --campaign_name "Q1 Outreach - Tech Startups" \
       --csv_path "/path/to/leads.csv" \
       --region "US Eastern" \
       --schedule_days "Monday,Tuesday,Wednesday,Thursday,Friday" \
       --schedule_start_hour 9 \
       --schedule_end_hour 17 \
       --sequences_json '{"sequences": [...]}' \
       --daily_limit 30
   ```

### AI Mode Workflow

1. **Collect AI generation parameters:**
   - Campaign description (e.g., "Outreach to tech startup CTOs offering API security audit")
   - Target audience (e.g., "CTOs of Series A tech startups")
   - Value proposition (e.g., "Free API security audit worth $5000")
   - Tone (e.g., "professional but friendly")
   - Number of follow-ups
   - Follow-up delays (e.g., 3, 5 days)
   - Thinking budget (optional, default: 10000 tokens)

2. **Generate copy with Claude:**
   ```bash
   python3 execution/smartlead_generate_copy.py \
       --campaign_description "..." \
       --target_audience "..." \
       --value_proposition "..." \
       --num_followups 2 \
       --tone "professional but friendly" \
       --thinking_budget 10000
   ```

3. **Review generated copy:**
   - Claude outputs email sequences in JSON format
   - User reviews subjects and bodies
   - User can edit/modify before proceeding

4. **Collect remaining parameters:**
   - Campaign name
   - CSV path with leads
   - Region
   - Schedule days
   - Schedule hours

5. **Create campaign** (same as Manual Mode, using generated sequences)

## Tools

### Lead Tracker
**Script:** `execution/lead_tracker.py`
**Purpose:** Global lead deduplication and tracking
**Commands:**
- `check` - Check CSV for duplicates and output filtered CSV
- `log` - Log leads to tracking sheet after campaign creation
- `init` - Initialize the tracking sheet (first time only)

**Usage:**
```bash
# Check for duplicates (standalone)
python3 execution/lead_tracker.py check \
    --csv_path "leads.csv" \
    --output_path "filtered_leads.csv"

# Log leads (standalone)
python3 execution/lead_tracker.py log \
    --csv_path "leads.csv" \
    --campaign_name "Q1 Outreach"
```

### AI Copy Generation
**Script:** `execution/smartlead_generate_copy.py`
**Purpose:** Generate email sequences using Claude API
**Model:** Claude Opus 4.5 with extended thinking
**Input:** Campaign context + example campaigns
**Output:** JSON with email sequences

### Campaign Creation
**Script:** `execution/smartlead_create_campaign.py`
**Purpose:** Create campaign in SmartLead via 8-step API workflow with lead deduplication
**Input:** Campaign parameters + email sequences (from manual or AI)
**Output:** Campaign ID, dashboard URL, and tracking sheet URL

### Example Campaigns Template
**File:** `execution/templates/smartlead_example_campaigns.json`
**Purpose:** Stores 2-3 successful campaign examples for Claude to learn from
**Format:** JSON with campaign context, sequences, and performance notes

**Required structure:**
```json
{
  "examples": [
    {
      "campaign_name": "Campaign Name",
      "context": {
        "target_audience": "Who you're targeting",
        "value_proposition": "What you're offering",
        "tone": "Desired tone",
        "industry": "Industry/vertical"
      },
      "sequences": [
        {"seq_number": 1, "subject": "...", "body": "...", "delay_days": 0},
        {"seq_number": 2, "subject": "", "body": "...", "delay_days": 3}
      ],
      "performance": {"notes": "What worked well"}
    }
  ],
  "_instructions": {
    "personalization_variables": ["{{first_name}}", "{{company_name}}"],
    "style_principles": ["Key patterns that work"],
    "timing_notes": ["Best send times"]
  }
}
```

**Note:** The AI generator uses comprehensive spam avoidance rules built into the system prompt. Key patterns it follows:
- Avoids spam trigger words (ROI, pricing, "free trial", "act now", urgency language)
- Uses proven high-performing patterns (interest CTAs, social proof, soft openings)
- Enforces plain text, 50-125 words, 3rd-grade reading level
- Empty subject on Email 2 creates threaded reply; new subject on Email 3 for breakup

## Global Lead Tracking

All leads used in campaigns are tracked in a central Google Sheet to prevent duplicate outreach.

**Tracking Sheet:** "Global List of Used Leads in Cold Email Campaigns"
**URL:** https://docs.google.com/spreadsheets/d/1Fi8WfxiwtWsTWL9I0YYZJhWdU9GLzhE5Cp75ClY3-Xc

**Tracked Fields:**
| Field | Description |
|-------|-------------|
| email | Lead's email address (used as unique identifier) |
| first_name | Lead's first name |
| last_name | Lead's last name |
| company_name | Lead's company |
| country | Lead's country (extracted from location if available) |
| campaign_name | Name of the campaign the lead was added to |
| date_added | Date the lead was logged (YYYY-MM-DD) |

**Deduplication Behavior:**
- Before creating a campaign, all emails in the CSV are checked against the tracking sheet
- Leads that already exist in the tracking sheet are automatically removed
- Only new (never-contacted) leads are uploaded to SmartLead
- After successful campaign creation, new leads are logged to the tracking sheet

**To skip deduplication:** Add `--skip_deduplication` flag (use with caution)

## API Workflow (8 Steps)

The campaign creation script performs these steps:

1. **Deduplicate Leads** → Check CSV against global tracking sheet, filter out duplicates
2. **Create Campaign** → POST `/api/v1/campaigns/create`
3. **Add Email Sequences** → POST `/api/v1/campaigns/{id}/sequences`
4. **Configure Settings** → POST `/api/v1/campaigns/{id}/settings` (plain text, no tracking)
5. **Set Schedule** → POST `/api/v1/campaigns/{id}` (timezone, days, hours)
6. **Get Email Accounts** → GET `/api/v1/email-accounts/`
7. **Attach Email Accounts** → POST `/api/v1/campaigns/{id}/email-accounts`
8. **Add Leads** → POST `/api/v1/campaigns/{id}/leads` (batches of 100)
9. **Log Leads** → Append new leads to global tracking sheet

## Inputs

### Required Parameters

| Parameter | Type | Example | Notes |
|-----------|------|---------|-------|
| `campaign_name` | string | "Q1 Outreach - Tech Startups" | Campaign name in SmartLead |
| `csv_path` | path | "/path/to/leads.csv" | Absolute path to CSV file |
| `region` | string | "US Eastern" | See supported regions below |
| `schedule_days` | list | ["Monday", "Tuesday", "Wednesday"] | Days to send emails |
| `schedule_start_hour` | int | 9 | Start hour (0-23, in lead's timezone) |
| `schedule_end_hour` | int | 17 | End hour (0-23, in lead's timezone) |
| `email_sequences` | list | See below | Email sequences (manual or AI-generated) |

### Optional Parameters

| Parameter | Default | Notes |
|-----------|---------|-------|

### CSV Format

**Required columns:**
- `email` - Lead's email address

**Optional columns:**
- `first_name` - For {{first_name}} personalization
- `last_name` - For {{last_name}} personalization
- `company_name` - For {{company_name}} personalization
- `phone_number` - For {{phone_number}} personalization
- `website` - For {{website}} personalization

### Email Sequences Structure

```json
[
  {
    "seq_number": 1,
    "subject": "Subject line here (use {{first_name}}, {{company_name}} for personalization)",
    "body": "Email body here...\n\nPlain text only, line breaks preserved.",
    "delay_days": 0
  },
  {
    "seq_number": 2,
    "subject": "",
    "body": "Follow-up body...\n\n(Empty subject creates threaded reply)",
    "delay_days": 3
  }
]
```

### Supported Regions & Timezones

| Region | IANA Timezone |
|--------|---------------|
| US Eastern | America/New_York |
| US Central | America/Chicago |
| US Mountain | America/Denver |
| US Pacific | America/Los_Angeles |
| UK | Europe/London |
| EU Central | Europe/Berlin |
| EU Western | Europe/Paris |
| Asia Singapore | Asia/Singapore |
| Asia Tokyo | Asia/Tokyo |
| Australia Sydney | Australia/Sydney |
| Australia Melbourne | Australia/Melbourne |

## Outputs

### Success Response

```json
{
  "success": true,
  "campaign_id": 12345,
  "campaign_url": "https://app.smartlead.ai/app/campaigns/12345",
  "total_leads": 150,
  "num_accounts": 3,
  "num_sequences": 3,
  "tracking_sheet_url": "https://docs.google.com/spreadsheets/d/1Fi8WfxiwtWsTWL9I0YYZJhWdU9GLzhE5Cp75ClY3-Xc"
}
```

### Campaign Dashboard

- **URL Format:** `https://app.smartlead.ai/app/campaigns/{campaign_id}`
- **Features:** View sequences, leads, analytics, settings

## Edge Cases & Error Handling

### No Sender Accounts

**Error:** "No working email accounts found in SmartLead"

**Fix:**
1. Go to SmartLead dashboard
2. Add email accounts under Settings > Email Accounts
3. Verify SMTP and IMAP connections
4. Retry campaign creation

### Invalid Timezone/Region

**Error:** "Invalid region: XYZ"

**Fix:** Use one of the supported regions listed above

### Empty CSV

**Error:** "No valid leads found after email validation"

**Possible causes:**
- CSV is empty
- Email column missing
- All emails invalid format

**Fix:** Check CSV has `email` column with valid email addresses

### Invalid Schedule

**Error:** "Start hour (17) must be before end hour (9)"

**Fix:** Ensure `schedule_start_hour < schedule_end_hour`

### API Rate Limit

**Handling:** Automatic retry with exponential backoff
- Script implements 200ms delay between requests (5 req/sec)
- SmartLead limit: 10 requests per 2 seconds
- Retries up to 3 times on failure

### Duplicate Leads (Global Deduplication)

**Handling:** Two-layer deduplication
1. **Global tracking sheet** - Leads used in ANY previous campaign are filtered out before upload
2. **SmartLead internal** - SmartLead also skips duplicates within its system

**Deduplication output:**
- Total leads in CSV
- Duplicates removed (from global tracking)
- New leads uploaded

**If all leads are duplicates:**
- Script exits with error
- Message: "No new leads after deduplication!"
- Solution: Provide new leads or use `--skip_deduplication` flag

### API Key Exposure

**Security:** API key automatically redacted from error logs
- 400/404 errors sanitized before logging
- Prevents accidental key exposure in logs/monitoring

### Email Validation

**Validation:** Invalid emails skipped during lead import
- Regex pattern: `^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$`
- Invalid emails logged with row numbers
- Campaign continues with valid emails only

## API Constraints

- **Base URL:** `https://server.smartlead.ai/api/v1`
- **Authentication:** Query parameter `?api_key={key}` on all requests
- **Rate Limit:** 10 requests per 2 seconds (script uses 200ms delay = 5 req/sec for safety margin)
- **Lead Batching:** Maximum 100 leads per request
- **Timezone Format:** IANA format (e.g., "America/Los_Angeles")
- **Days Format:** Array of 0-6 (0=Sunday, 6=Saturday)
- **Time Format:** 24-hour "HH:MM" strings (e.g., "09:00", "17:00")
- **Retry Logic:** 3 attempts with exponential backoff (2^attempt seconds)
- **Min Time Between Emails:** 5 minutes (schedule setting)
- **Max New Leads Per Day Per Campaign:** 100 (schedule setting)
- **Plain Text Enforcement:** `send_as_plain_text: true` + `track_settings: ["DONT_TRACK_EMAIL_OPEN", "DONT_TRACK_LINK_CLICK"]`
- **Stop on Reply:** `stop_lead_settings: "REPLY_TO_AN_EMAIL"`

## Example Commands

### Manual Mode - Simple Campaign

```bash
python3 execution/smartlead_create_campaign.py \
    --campaign_name "June Outreach - SaaS CTOs" \
    --csv_path "/Users/user/leads/saas_ctos.csv" \
    --region "US Eastern" \
    --schedule_days "Monday,Wednesday,Friday" \
    --schedule_start_hour 9 \
    --schedule_end_hour 17 \
    --sequences_json '{
      "sequences": [
        {
          "seq_number": 1,
          "subject": "Quick question about {{company_name}}",
          "body": "Hi {{first_name}},\n\nI noticed...",
          "delay_days": 0
        }
      ]
    }' \
    --daily_limit 30
```

### AI Mode - Generate Copy First

```bash
# Step 1: Generate copy
python3 execution/smartlead_generate_copy.py \
    --campaign_description "Offering free API security audits to SaaS CTOs" \
    --target_audience "CTOs of Series A-B SaaS companies" \
    --value_proposition "Free comprehensive API security audit (normally $5000)" \
    --num_followups 2 \
    --tone "professional, technical, direct" \
    --output /tmp/generated_copy.json

# Step 2: Review generated copy (user reviews JSON)

# Step 3: Create campaign with generated copy
python3 execution/smartlead_create_campaign.py \
    --campaign_name "API Security - June 2026" \
    --csv_path "/Users/user/leads/saas_ctos.csv" \
    --region "US Eastern" \
    --schedule_days "Monday,Tuesday,Wednesday,Thursday,Friday" \
    --schedule_start_hour 9 \
    --schedule_end_hour 17 \
    --sequences_file /tmp/generated_copy.json \
    --daily_limit 30
```

## Verification Checklist

After campaign creation, verify in SmartLead dashboard:

1. **Sequences Tab**
   - [ ] All email steps exist
   - [ ] Delays configured correctly
   - [ ] Subjects match input
   - [ ] Bodies preserve line breaks

2. **Settings Tab**
   - [ ] "Plain text" enabled
   - [ ] "Track opens" disabled
   - [ ] "Track clicks" disabled
   - [ ] "Stop on reply" enabled

3. **Schedule Tab**
   - [ ] Correct timezone
   - [ ] Correct days selected
   - [ ] Correct hours (start-end)
   - [ ] Daily limit per sender
   - [ ] Email sent every 5 minutes
   - [ ] Max new leads per day per campaign: 100

4. **Email Accounts Tab**
   - [ ] All available accounts attached
   - [ ] All accounts show "Active"

5. **Leads Tab**
   - [ ] Total count matches CSV
   - [ ] Personalization variables populated
   - [ ] No obviously invalid emails

## Cost Estimation

### SmartLead Costs
- Based on SmartLead plan (not per-campaign)
- No additional cost per API call
- Check SmartLead dashboard for plan limits

### AI Copy Generation Costs
- **Model:** Claude Opus 4.5 (claude-opus-4-5-20251101)
- **Pricing:** ~$15/1M input tokens, ~$75/1M output tokens
- **Typical Cost:** $0.10-0.50 per campaign (depends on thinking budget)
- **Thinking Budget:** Default 10,000 tokens; adjustable via `--thinking_budget` flag
- **Logged:** Token usage and estimated cost logged after each API call per CLAUDE.md safety constraints
- **Cost Confirmation:** If estimated cost exceeds $5, confirm with user before proceeding

---

## Changelog

### 2026-01-22 - Global Lead Deduplication
- Added global lead tracking via Google Sheet ("Global List of Used Leads in Cold Email Campaigns")
- New script: `execution/lead_tracker.py` for checking duplicates and logging leads
- Modified `smartlead_create_campaign.py` to integrate deduplication:
  - Step 0: Deduplicate leads against global tracking sheet
  - Step 8: Log new leads to tracking sheet after campaign creation
- Added `--skip_deduplication` flag to bypass deduplication if needed
- Tracking sheet fields: email, first_name, last_name, company_name, country, campaign_name, date_added
- Updated workflow from 7 steps to 8 steps (plus logging)

### 2026-01-15 - Documentation Enhancement (Post Self-Annealing)
- Added `--thinking_budget` parameter documentation for AI copy generation
- Expanded example campaigns template structure with full JSON schema
- Added comprehensive spam avoidance rules summary for AI generator
- Enhanced API constraints section with exact implementation details:
  - 200ms delay for 5 req/sec (safety margin under 10/2sec limit)
  - Plain text enforcement payload structure
  - Stop on reply configuration
  - Min time between emails (10 minutes default)
- Added model ID (claude-opus-4-5-20251101) for AI copy generation
- Added CLAUDE.md safety constraint reference for cost logging
- Clarified time format with examples ("09:00", "17:00")

### 2026-01-14 - Initial Creation
- Created directive for SmartLead cold email campaign system
- Dual-mode architecture: Manual copy OR AI-generated copy
- 7-step API workflow implementation
- Plain text emails with no tracking
- Region-based timezone scheduling
- Automatic sender account attachment
- CSV lead import with batching (100 per request)
- Email validation before API submission
- API key sanitization in error logs
- Retry logic with exponential backoff
- Cost estimation for AI copy generation
