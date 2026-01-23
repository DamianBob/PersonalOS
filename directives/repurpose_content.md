---
description: Generate LinkedIn posts from lead magnets using voice profile
triggers:
  - "make new content"
  - "new content for linkedin"
  - "use the lead magnets"
  - "repurpose"
  - "create linkedin posts"
  - "generate posts from"
  - "turn this into content"
  - "content from lead magnet"
inputs: Lead magnet file path (in content/input/ directory), content/voice-profile.md must exist
outputs: LinkedIn content saved to content/output/[lead-magnet-name].md
---

# Repurpose Content Directive

Transform lead magnets into LinkedIn content using the established voice profile.

## Prerequisites

1. `content/voice-profile.md` exists
2. Lead magnet file exists in `content/input/` directory (fetched via `execution/fetch_doc.py`)

## Workflow

### Step 1: Validate Prerequisites

```python
# Check voice profile exists
if not exists("content/voice-profile.md"):
    error("Voice profile not found. Run /setup-voice first.")

# Check lead magnet exists
if not exists(lead_magnet_path):
    error(f"Lead magnet not found at {lead_magnet_path}")
```

### Step 2: Analyze Lead Magnet

Extract these elements from the document:

| Element | Description | Example |
|---------|-------------|---------|
| Core thesis | Main argument or insight | "Manual systems don't scale past 10 employees" |
| Key frameworks | Step-by-step processes | "5 Pipeline Leaks framework" |
| Specific stories | Case studies, data points | "Agency reduced response time by 90%" |
| Contrarian takes | Challenges to conventional wisdom | "You don't have a traffic problem" |
| Actionable advice | Immediate implementation steps | "Define 5 hard qualification criteria" |
| Quotable lines | Standalone memorable phrases | "Feed chaos, automate chaos" |

### Step 3: Generate Content

Apply voice profile to create:

#### Full Text Posts (5-8 posts)

Generate variety:
1. **Contrarian take** - Challenge common belief using lead magnet insight
2. **Story post** - Specific example from document
3. **Framework post** - Step-by-step process
4. **Insight post** - One key lesson with context
5. **Myth-busting** - "Most people think X. Here's why Y."
6. **Quick tip** - Short, actionable advice
7. **Question opener** - Start with provocative question
8. **List post** - Numbered takeaways

Post requirements:
- Use opening patterns from voice profile
- Match tone and sentence rhythm (short, punchy)
- Include specific examples (not generic)
- Vary length: short (100-200), medium (200-400), long (400-600 words)
- End with appropriate CTA

#### Hooks/Openers (10-15 hooks)

Create attention-grabbing first lines:
- Contrarian claims
- Specific numbers or results
- Provocative questions
- Pattern interrupts
- Story openings

#### Carousel Ideas (3-5 outlines)

For each carousel:
- Title slide: Hook
- Slides 2-8: One point per slide
- Final slide: CTA

### Step 4: Flag CTA Suitability

Tag each piece:
- `[CTA: Lead Magnet]` - Links to lead magnet (~30%)
- `[CTA: Standalone]` - Provides value alone (~50%)
- `[CTA: Engagement]` - Sparks discussion (~20%)

### Step 5: Write Output

Save to `content/output/[lead-magnet-name].md` with structure:

```markdown
# LinkedIn Content: [Lead Magnet Title]

Generated from: content/input/[filename].md
Created: [date]
Voice profile: content/voice-profile.md

---

## Full Text Posts

### Post 1: [Type]
[CTA: Type]

[Full post text]

---

## Hooks & Openers

1. [Hook]
2. [Hook]
...

---

## Carousel Ideas

### Carousel 1: [Title]
**Slides:**
1. [Title slide]
2. [Point]
...

---

## Source Material

- [Section]: [What was extracted]
```

## Anti-Patterns (NEVER Generate)

From voice profile:
- Generic inspiration ("Believe in yourself!")
- Engagement bait ("Agree?", "Thoughts?")
- Verbose padding (filler words)
- Empty team congratulations
- AI slop (corporate-sounding language)
- Hedging language ("might", "could potentially")
- Soft openings ("I've been thinking...")

## Execution Script

Use: `execution/generate_content.py` (when implemented)

For now, orchestration layer (Claude) handles content generation directly by:
1. Reading content/voice-profile.md
2. Reading the lead magnet from content/input/
3. Applying voice patterns to generate content
4. Writing output file to content/output/

## Success Criteria

- [ ] 5-8 full text posts generated
- [ ] 10-15 hooks created
- [ ] 3-5 carousel outlines
- [ ] All content matches voice profile tone
- [ ] CTA distribution balanced (30/50/20)
- [ ] Output saved to content/output/ directory

---

## Changelog
- 2026-01-19: Initial directive created from skill definition
