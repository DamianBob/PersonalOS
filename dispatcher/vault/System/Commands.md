# Available Commands

*Auto-generated on 2026-01-27 11:43*

---

## Telegram Commands

| Command | Description |
|---------|-------------|
| `/help` | Show help message |
| `/tools` | List available tools |
| `/status` | Show system status |
| `/memory <query>` | Search vault memory |
| `/vault` | Vault statistics |
| `/reminders` | List pending reminders |
| `/cancel` | Cancel pending action |
| `/refresh` | Refresh tool discovery |

---

## Internal Tools

These tools are called automatically by the assistant when needed.

### Memory Tools

**store_note**
- Save a note to the vault. Use for remembering information, storing entities, or saving learnings.
- Triggers: "remember", "save", "store"

**read_note**
- Read a specific note from the vault by folder and title.
- Triggers: "read note", "get note", "show note"

**list_notes**
- List all notes in a vault folder.
- Triggers: "list notes", "show notes", "what notes"

**keyword_search**
- Search vault notes by keyword (fallback when semantic search unavailable).
- Triggers: "find in vault", "search notes", "look for"

### Search Tools

**semantic_search**
- Search vault, directives, and documents using semantic similarity. Best for finding conceptually related content.
- Triggers: "search for", "find information", "look up"

**search_memory**
- Search through all stored memories and notes. Use this when user asks 'what did we discuss', 'do I have notes about', etc.
- Triggers: "remember", "recall", "what did we discuss"

**get_context**
- Retrieve relevant context for answering a question. Internal use for augmenting responses.

**index_document**
- Add a document to the search index for future retrieval.
- Triggers: "index", "add to search", "include in search"

**reindex**
- Force reindex of all vault content, directives, and skills.
- Triggers: "reindex", "rebuild index", "refresh index"

### Reminder Tools

**set_reminder**
- Schedule a reminder notification. Can specify exact time or relative time.
- Triggers: "remind me", "set reminder", "remind at"

**list_reminders**
- Show all pending reminders.
- Triggers: "show reminders", "list reminders", "what reminders"

**cancel_reminder**
- Cancel a scheduled reminder by its ID or by matching message text.
- Triggers: "cancel reminder", "delete reminder", "remove reminder"

### Calendar Tools

**get_schedule**
- Get calendar events for a specific date or today.
- Triggers: "what's on my calendar", "my schedule", "what do I have today"

**create_calendar_event**
- Create a new calendar event.
- Triggers: "schedule", "create event", "add to calendar"

**check_free_time**
- Check when you're free on a given day.
- Triggers: "when am I free", "availability", "free time"

**get_upcoming_events**
- Get your next N calendar events.
- Triggers: "upcoming events", "next events", "what's coming up"

**cancel_event**
- Cancel a calendar event by ID or by searching for it by title.
- Triggers: "cancel event", "cancel meeting", "delete event"

---

## Claude Code Skills

These skills can be triggered via Claude Code with `/<skill-name>`.

**/algorithmic-art**
- Creating algorithmic art using p5.js with seeded randomness and interactive parameter exploration. U

**/canvas-design**
- Create beautiful visual art in .png and .pdf documents using design philosophy. You should use this 

**/doc-coauthoring**
- Guide users through a structured workflow for co-authoring documentation. Use when user wants to wri

**/documenter-subagent**
- Update directives to reflect script changes, learnings from self-annealing, API discoveries. Use aft

**/docx**
- Comprehensive document creation, editing, and analysis with support for tracked changes, comments, f

**/fetch-doc**
- Fetch and convert web documents (Google Docs, PDFs, articles) to markdown for processing. Use when u
- Triggers: "fetch this document", "grab this lead magnet", "download this"

**/frontend-design**
- Create distinctive, production-grade frontend interfaces with high design quality. Use this skill wh

**/internal-comms**
- A set of resources to help me write all kinds of internal communications, using the formats that my 

**/lead-magnet-creator**
- Create evergreen lead magnets (checklists, blueprints, maps, tests, guides) for content marketing an

**/mcp-builder**
- Guide for creating high-quality MCP (Model Context Protocol) servers that enable LLMs to interact wi

**/pdf**
- Comprehensive PDF manipulation toolkit for extracting text and tables, creating new PDFs, merging/sp

**/pptx**
- Presentation creation, editing, and analysis. When Claude needs to work with presentations (.pptx fi

**/repurpose-content**
- Generate viral LinkedIn content from lead magnets using voice profile and SLAY framework. Use when u
- Triggers: "make new content", "new content for linkedin", "use the lead magnets"

**/reviewer-subagent**
- Review execution scripts for efficiency, security, best practices. Use after creating/modifying scri

**/setup-voice**
- Analyze writing samples to create a reusable voice profile for content generation. Use when the user
- Triggers: "setup voice", "create voice profile", "analyze my writing"

**/skill-creator**
- Guide for creating effective skills. This skill should be used when users want to create a new skill

**/slack-gif-creator**
- Knowledge and utilities for creating animated GIFs optimized for Slack. Provides constraints, valida

**/theme-factory**
- Toolkit for styling artifacts with a theme. These artifacts can be slides, docs, reportings, HTML la

**/web-artifacts-builder**
- Suite of tools for creating elaborate, multi-component claude.ai HTML artifacts using modern fronten

**/webapp-testing**
- Toolkit for interacting with and testing local web applications using Playwright. Supports verifying

**/xlsx**
- Comprehensive spreadsheet creation, editing, and analysis with support for formulas, formatting, dat

---

## Directives

Automation scripts that can be executed.

**Authenticate Google Calendar**
- Authenticate Google Calendar API to enable calendar access in dispatcher
- Triggers: "setup google calendar", "authenticate calendar", "calendar not working"
- Script: `execution/authenticate_google_calendar.py`

**Fetch Lead Magnet**
- Fetch and convert web documents to markdown for processing
- Triggers: "fetch this document", "grab this lead magnet", "download this pdf"
- Script: `execution/fetch_doc.py`

**Notify Task Completion** (Paid API)
- Play notification sound when tasks complete
- Triggers: "task finished", "notify user", "alert completion"
- Script: `execution/notify_complete.py`

**Organize Google Sheet** (Paid API)
- Organize Google Sheet entries with rule-based delete/sort/group/filter/column operations. Interactiv
- Script: `execution/organize_sheet.py`

**Repurpose Content**
- Generate LinkedIn posts from lead magnets using voice profile
- Triggers: "make new content", "new content for linkedin", "use the lead magnets"
- Script: `execution/fetch_doc.py`

**Setup Voice**
- Analyze writing samples to create reusable voice profile
- Triggers: "setup voice", "create voice profile", "analyze my writing"
- Script: `execution/analyze_voice.py`

**Smartlead Campaigns** (Paid API)
- Create plain-text cold email campaigns via SmartLead with manual or AI-generated copy and global lea
- Triggers: "create smartlead campaign", "send cold emails", "setup email outreach"
- Script: `execution/smartlead_create_campaign.py`

**Track Directive Changes** (Paid API)
- Automatically append changelog entries to directives when they are modified
- Triggers: "track directive changes", "directive changelog", "inline changelog"

**Update Directives**
- Review scripts and update directives to reflect current behavior
- Triggers: "update directives", "review documentation", "sync directives"

---

## Natural Language Examples

The assistant understands natural language. Here are some examples:

### Memory
- "Remember that John's email is john@example.com"
- "What did we discuss about the API?"
- "Search my notes for meeting summaries"

### Reminders
- "Remind me at 7:30 PM to leave for the exam"
- "Set a reminder for tomorrow at 9am"
- "What reminders do I have?"

### Calendar
- "What's on my calendar today?"
- "Schedule a meeting tomorrow at 2pm"
- "When am I free this afternoon?"

### Combined
- "I have an exam at 8pm, remind me at 7:30 to leave"
- "Check my schedule and find a free slot for a 1-hour meeting"
