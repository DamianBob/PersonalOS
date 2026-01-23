---
name: repurpose-content
description: Generate LinkedIn content from lead magnets using voice profile. Use when user wants to create content, make posts, repurpose documents, turn lead magnets into LinkedIn posts, or needs new content for social media.
model: opus
triggers:
  - "make new content"
  - "new content for linkedin"
  - "use the lead magnets"
  - "repurpose"
  - "create linkedin posts"
  - "generate posts from"
  - "turn this into content"
  - "content from lead magnet"
  - "I need some new content"
  - "let's make some content"
  - "create posts from"
  - "generate content"
  - "linkedin content"
directive: directives/repurpose_content.md
---

# /repurpose

Generate LinkedIn content from a lead magnet using the voice profile.

## Usage

```
/repurpose <lead-magnet-file>
```

**Arguments:**
- `lead-magnet-file`: Path to fetched lead magnet in `content/input/` directory (markdown file)

**Example:**
```
/repurpose-content content/input/my-lead-magnet.md
```

## Prerequisites

1. Voice profile must exist at `content/voice-profile.md`
2. Lead magnet must be fetched to `content/input/` directory (via `execution/fetch_doc.py`)

## What This Does

1. Reads the lead magnet content
2. Loads the voice profile
3. Extracts key insights, frameworks, and stories from the lead magnet
4. Generates LinkedIn content in the user's authentic voice:
   - Full text posts (ready to publish)
   - Hooks/openers (attention-grabbing first lines)
   - Carousel ideas (outline format)
5. Flags posts for CTA suitability
6. Saves all output to `content/output/[lead-magnet-name].md`

## Instructions

When this skill is invoked:

### 1. Load Prerequisites

- Read `content/voice-profile.md`
- If missing, error: "Voice profile not found. Run /setup-voice first."
- Read the lead magnet file from provided path
- If missing, error: "Lead magnet not found at [path]"

### 2. Analyze Lead Magnet

Extract from the document:
- **Core thesis**: What's the main argument or insight?
- **Key frameworks**: Step-by-step processes or mental models
- **Specific stories**: Concrete examples, case studies, data points
- **Contrarian takes**: Challenges to conventional wisdom
- **Actionable advice**: Things the reader can do immediately
- **Quotable lines**: Memorable phrases that could standalone

### 3. Generate LinkedIn Content

Apply the voice profile to generate content. Create:

#### Full Text Posts (5-8 posts)

For each post:
- Use opening pattern from voice profile
- Match tone and sentence rhythm
- Include specific examples (not generic)
- Vary length: some short (100-200 words), some medium (200-400 words), some long (400-600 words)
- End with appropriate CTA or value statement

**Post types to create:**
1. **Contrarian take**: Challenge a common belief using insight from lead magnet
2. **Story post**: Tell a specific example from the document
3. **Framework post**: Share a step-by-step process
4. **Insight post**: One key lesson with context
5. **Myth-busting post**: "Most people think X. Here's why Y."
6. **Quick tip**: Short, actionable advice
7. **Question opener**: Start with provocative question
8. **List post**: Numbered takeaways from a section

#### Hooks/Openers (10-15 hooks)

Attention-grabbing first lines that could start posts:
- Contrarian claims
- Specific numbers or results
- Provocative questions
- Pattern interrupts
- Story openings ("Last week I...")

Each hook should:
- Stop the scroll
- Match the voice profile tone
- Be usable across multiple post types

#### Carousel Ideas (3-5 outlines)

For each carousel:
- **Title slide**: Hook that grabs attention
- **Slides 2-8**: Key points (one per slide, short text)
- **Final slide**: CTA or takeaway

Topics for carousels:
- Framework breakdowns
- Step-by-step guides
- Myth vs reality comparisons
- Before/after transformations
- Key lessons learned

### 4. Flag CTA Suitability

For each piece of content, add a flag:
- `[CTA: Lead Magnet]` - This post should link to the lead magnet
- `[CTA: Standalone]` - This post provides value without requiring the lead magnet
- `[CTA: Engagement]` - This post is designed to spark discussion

Balance: Roughly 30% should link to lead magnet, 70% standalone value.

### 5. Write Output

Save all content to `content/output/[lead-magnet-name].md` with this structure:

```markdown
# LinkedIn Content: [Lead Magnet Title]

Generated from: content/input/[filename].md
Created: [date]
Voice profile: content/voice-profile.md

---

## Full Text Posts

### Post 1: [Type - e.g., "Contrarian Take"]
[CTA: Lead Magnet]

[Full post text]

---

### Post 2: [Type]
[CTA: Standalone]

[Full post text]

---

[Continue for all posts...]

---

## Hooks & Openers

1. [Hook text]
2. [Hook text]
3. [Hook text]
[Continue...]

---

## Carousel Ideas

### Carousel 1: [Title]
**Slides:**
1. [Title slide hook]
2. [Point 1]
3. [Point 2]
[Continue...]
**Final:** [CTA]

---

[Continue for all carousels...]

---

## Source Material

Key sections from lead magnet that generated this content:
- [Section 1]: [Brief note on what was extracted]
- [Section 2]: [Brief note]
[Continue...]
```

### 6. Confirm Completion

Print summary:
- Number of full posts generated
- Number of hooks created
- Number of carousel ideas
- Output file path
- CTA distribution (X% lead magnet, Y% standalone)

## Anti-Patterns to Avoid

From PROJECT.md - NEVER generate:
- Generic inspiration ("Believe in yourself!")
- Engagement bait ("Agree?", "Thoughts?")
- Verbose padding (filler words and phrases)
- Empty team congratulations
- AI slop (generic, corporate-sounding language)

## Output

- Creates `content/output/[lead-magnet-name].md` with all generated content
- Prints summary to console

## Requirements Addressed

- CONT-01: User can run /repurpose on fetched lead magnets
- CONT-02: Output includes full text posts
- CONT-03: Output includes hooks/openers
- CONT-04: Output includes carousel ideas
- CONT-05: Posts flagged for CTA suitability
- CONT-06: All output saved to single file in content/output/
