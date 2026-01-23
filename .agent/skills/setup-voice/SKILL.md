---
name: setup-voice
description: Analyze writing samples to create a reusable voice profile for content generation. Use when the user wants to analyze their writing style, create a voice profile, learn their tone, or setup voice from posts.
model: opus
triggers:
  - "setup voice"
  - "create voice profile"
  - "analyze my writing"
  - "learn my voice"
  - "voice from posts"
  - "analyze linkedin posts"
  - "analyze my posts"
  - "create a profile from my writing"
directive: directives/setup_voice.md
---

# /setup-voice

Analyze LinkedIn posts to create a reusable voice profile.

## Usage

```
/setup-voice <path-to-linkedin-posts>
```

**Arguments:**
- `path-to-linkedin-posts`: Path to a text file containing LinkedIn posts (one post per section, separated by `---`)

**Example:**
```
/setup-voice linkedin-posts.txt
```

## What This Does

1. Reads the provided LinkedIn posts file
2. Analyzes writing patterns across all posts
3. Identifies distinctive voice characteristics:
   - Contrarian takes (challenges to conventional wisdom)
   - Specific stories and examples
   - Actionable frameworks
   - Sentence structure patterns
   - Opening/closing patterns
   - Vocabulary tendencies
   - Anti-patterns to avoid
4. Saves analysis to `content/voice-profile.md`

## Instructions

When this skill is invoked:

1. **Read the input file**
   - Parse the file at the provided path
   - Split posts by `---` separator or blank lines if no separator found
   - Count total posts analyzed

2. **Analyze each post for patterns**

   For each post, identify:
   - **Opening style**: How does it start? (question, statement, story, contrarian claim)
   - **Structure**: Short punchy sentences? Longer explanations? Lists?
   - **Tone markers**: Direct? Conversational? Provocative?
   - **Specific examples**: Names, numbers, concrete details
   - **Frameworks**: Step-by-step processes, mental models
   - **Contrarian elements**: What conventional wisdom is challenged?
   - **CTA style**: How do posts end?

3. **Synthesize patterns across all posts**

   Create aggregate analysis:
   - Most common opening types
   - Typical sentence length and rhythm
   - Recurring phrases or structures
   - Topics and themes
   - Voice characteristics (direct, raw, no-fluff as specified in PROJECT.md)

4. **Generate voice-profile.md**

   Write to `content/voice-profile.md` with this structure:

   ```markdown
   # Voice Profile

   Generated from: [X] LinkedIn posts
   Created: [date]

   ## Voice Characteristics

   ### Tone
   [Analysis of overall tone - direct, conversational, etc.]

   ### Opening Patterns
   [How posts typically start - with examples]

   ### Structure Patterns
   [Sentence rhythm, paragraph length, use of lists]

   ### Signature Elements
   [Unique phrases, recurring structures, distinctive markers]

   ## Content Patterns

   ### Contrarian Takes
   [Examples of challenging conventional wisdom]

   ### Stories & Examples
   [How concrete examples are used]

   ### Frameworks
   [Actionable step-by-step patterns]

   ## Anti-Patterns (What to Avoid)
   [Based on PROJECT.md: generic inspiration, engagement bait, verbose padding, empty team congratulations, AI slop]

   ## Sample Phrases
   [Direct quotes that exemplify the voice]

   ## Usage Notes
   [How to apply this profile when generating content]
   ```

5. **Confirm completion**
   - Print summary of what was analyzed
   - Confirm content/voice-profile.md was created
   - Note the key voice characteristics identified

## Output

- Creates `content/voice-profile.md`
- Prints summary to console

## Requirements Addressed

- VOICE-01: User can run /setup-voice to create voice profile
- VOICE-02: Profile captures distinctive patterns
- VOICE-03: Profile saved to content/voice-profile.md
