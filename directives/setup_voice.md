---
description: Analyze writing samples to create reusable voice profile
triggers:
  - "setup voice"
  - "create voice profile"
  - "analyze my writing"
  - "learn my voice"
  - "voice from posts"
  - "analyze linkedin posts"
inputs: Path to text file with writing samples (posts separated by ---)
outputs: content/voice-profile.md
---

# Setup Voice Directive

Analyze writing samples (LinkedIn posts, blog posts, etc.) to create a reusable voice profile for content generation.

## Prerequisites

- Text file with writing samples
- Posts separated by `---` or blank lines

## Workflow

### Step 1: Read Input File

```python
# Parse the provided file
posts = read_file(input_path).split("---")
post_count = len(posts)
```

### Step 2: Analyze Each Post

For each post, identify:

| Pattern | What to Look For |
|---------|-----------------|
| Opening style | Question, statement, story, contrarian claim |
| Structure | Short punchy sentences? Lists? Longer explanations? |
| Tone markers | Direct? Conversational? Provocative? |
| Specific examples | Names, numbers, concrete details |
| Frameworks | Step-by-step processes, mental models |
| Contrarian elements | What conventional wisdom is challenged? |
| CTA style | How do posts end? |

### Step 3: Synthesize Patterns

Create aggregate analysis across all posts:

- Most common opening types
- Typical sentence length and rhythm
- Recurring phrases or structures
- Topics and themes
- Voice characteristics (direct, raw, no-fluff)

### Step 4: Generate voice-profile.md

Write to `content/voice-profile.md` with this structure:

```markdown
# Voice Profile

Generated from: [X] posts
Created: [date]

## Voice Characteristics

### Tone
[Analysis of overall tone]

### Opening Patterns
[How posts typically start - with examples]

### Structure Patterns
[Sentence rhythm, paragraph length, use of lists]

### Signature Elements
[Unique phrases, recurring structures]

## Content Patterns

### Contrarian Takes
[Examples of challenging conventional wisdom]

### Stories & Examples
[How concrete examples are used]

### Frameworks
[Actionable step-by-step patterns]

## Anti-Patterns (What to Avoid)
[Based on analysis: generic inspiration, engagement bait, verbose padding, etc.]

## Sample Phrases
[Direct quotes that exemplify the voice]

## Usage Notes
[How to apply this profile when generating content]
```

### Step 5: Confirm Completion

Report:
- Number of posts analyzed
- Key voice characteristics identified
- Output file location

## Execution

Currently handled by orchestration layer (Claude) directly.

Future: `execution/analyze_voice.py` could use NLP to:
- Calculate average sentence length
- Identify most common opening words
- Extract recurring n-grams
- Score tone (formal vs conversational)

## Success Criteria

- [ ] All posts parsed successfully
- [ ] Voice characteristics documented
- [ ] Opening patterns with examples
- [ ] Anti-patterns identified
- [ ] Sample phrases extracted
- [ ] content/voice-profile.md created

---

## Changelog
- 2026-01-19: Initial directive created from skill definition
