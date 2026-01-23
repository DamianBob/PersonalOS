# Diagnostic Frameworks Reference

Reusable patterns for building diagnostic components within lead magnets.

## Quick Diagnostic Patterns

### Pattern 1: Comparison Check
Compare expected vs. actual state.

```
Step 1: Count [metric] from [source A]
Step 2: Count [same metric] from [source B]
Step 3: Compare the two numbers
Step 4: If mismatch exists, [conclusion]
```

**Example:** Compare inbound lead count across all channels vs. CRM entries yesterday.

### Pattern 2: Team Alignment Check
Test for consistency across team members.

```
Step 1: Ask [number] team members: "[specific question]"
Step 2: Compare their answers
Step 3: If answers differ, [conclusion]
```

**Example:** Ask three people "What makes a qualified lead?" and check if answers match.

### Pattern 3: Time-Based Audit
Measure response or completion times.

```
Step 1: Pull [number] recent [items] from [system]
Step 2: For each, check timestamp between [event A] and [event B]
Step 3: Calculate average time
Step 4: Score against benchmark
```

**Example:** Pull ten leads, measure time from creation to first reply.

### Pattern 4: Existence/Documentation Check
Verify if something exists in written form.

```
Step 1: Ask: "Do you have a documented [thing]?"
Step 2: If yes, verify it exists and is current
Step 3: If no or outdated, [conclusion]
```

**Example:** "Do you have a written follow-up sequence?"

### Pattern 5: Percentage/Ratio Check
Calculate a ratio from observable data.

```
Step 1: Count total [items] in [timeframe]
Step 2: Count [problematic subset] of those items
Step 3: Calculate percentage: (subset / total) x 100
Step 4: Score against thresholds
```

**Example:** Count deals with no activity in 7 days / total active deals.

## Scoring System Templates

### 3-Tier Scoring (Standard)

```
**0 undesirable answers:** [System] is strong. [Positive state].

**1 to 2 undesirable answers:** Moderate [issues]. Fixable with [approach].

**3+ undesirable answers:** Critical [problem]. [Severe consequence].
```

### Percentage-Based Scoring

```
**0-10%:** Strong. [Positive state].

**10-30%:** Moderate issues. [Fixable state].

**30%+:** Critical. [Severe state].
```

### Time-Based Scoring

```
**Under [fast time]:** Strong response discipline.

**Between [fast] and [slow]:** Losing conversion. Fixable with [approach].

**Over [slow time]:** Critical leak. [Consequence].
```

## Revenue Impact Calculation Templates

### Lead Loss Template

```
Assume:
- [X] leads per month
- [Y]% fall through [gap type]
- Average client value: $[Z]
- Close rate: [W]%

Math:
- [X] x [Y]% = [lost leads] per month
- [lost leads] x 12 = [annual lost leads]
- [annual lost leads] x [W]% = [potential clients lost]
- [potential clients] x $[Z] = **$[total] in lost annual revenue**
```

### Time Waste Template

```
Assume:
- [X] [items] per month
- [Y] minutes wasted per [item]
- Blended hourly cost: $[Z]

Math:
- [X] x [Y] minutes = [total minutes] per month
- [total minutes] / 60 = [hours] per month
- [hours] x 12 = [annual hours]
- [annual hours] x $[Z] = **$[total] in annual wasted capacity**
```

### Conversion Improvement Template

```
Assume:
- Current conversion: [X]%
- Improved conversion: [Y]%
- [Z] opportunities per month
- Average value: $[W]

Math:
- Current: [Z] x [X]% = [current closes] per month
- Improved: [Z] x [Y]% = [improved closes] per month
- Difference: [improved - current] per month
- Annual: [difference] x 12 = [additional closes]
- [additional closes] x $[W] = **$[total] in additional annual revenue**
```

## Common Blind Spot Categories

Use these as starting points when identifying blind spots:

### Process Blind Spots
- Manual steps that should be automated
- Steps that depend on memory
- Inconsistent execution across team members
- Missing documentation

### Data Blind Spots
- Duplicate records
- Missing fields
- Stale/outdated information
- Fragmented across systems

### Timing Blind Spots
- Response delays
- Follow-up gaps
- Stagnant pipeline stages
- Missed SLAs

### Ownership Blind Spots
- Unclear responsibility
- "Someone else will handle it" patterns
- Shared ownership with no accountability
- No escalation paths

### Visibility Blind Spots
- Status unknown without asking
- Metrics not tracked
- No single source of truth
- Reporting gaps

## Corrective Action Patterns

### Consolidation Action
"Consolidate all [fragmented things] into one [central location]. Every [item] should feed into [single destination]."

### Documentation Action
"Create a written [document type] that defines [what]. Include [components]. Make this visible to [audience]."

### Automation Action
"Use [tool type] to [automated action]. This removes reliance on [human bottleneck]."

### Enforcement Action
"Add [enforcement mechanism] that [prevents/requires] [behavior]. If [condition], [consequence]."

### Measurement Action
"Track [metric] [frequency]. Run a [report type] showing [data]. If [threshold], [action]."

### Assignment Action
"Assign [single owner] to [responsibility]. Define [specific criteria]. Make this non-negotiable."
