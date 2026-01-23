---
name: fetch-doc
description: Fetch and convert web documents (Google Docs, PDFs, articles) to markdown for processing. Use when user wants to import, download, or grab a document from a URL.
model: opus
triggers:
  - "fetch this document"
  - "grab this lead magnet"
  - "download this"
  - "get this article"
  - "import from url"
  - "fetch from google docs"
  - "get this pdf"
directive: directives/fetch_lead_magnet.md
---

# /fetch-doc

Fetch documents from URLs and save as markdown for content repurposing.

## Usage

```
/fetch-doc <url>
```

**Arguments:**
- `url`: URL of the document to fetch (Google Docs, PDF, web article)

**Example:**
```
/fetch-doc https://docs.google.com/document/d/1ABC123.../edit
```

## What This Does

1. Parses the provided URL
2. Authenticates with Google (if Google Docs)
3. Fetches and extracts document content
4. Converts to clean markdown format
5. Saves to `content/input/[document-name].md`

## Instructions

When this skill is invoked:

### 1. Validate URL

Supported sources:
- Google Docs: `https://docs.google.com/document/d/...`
- PDF files: Direct `.pdf` links
- Web articles: HTML pages

### 2. Execute Fetch Script

```bash
python execution/fetch_doc.py "<url>"
```

### 3. Verify Output

Check:
- File created in `content/input/` directory
- Content properly formatted
- Structure preserved (headers, lists)

### 4. Report Completion

Print:
- Source URL
- Output file path
- Word/character count
- Ready for `/repurpose` command

## Prerequisites

1. `credentials.json` - Google OAuth credentials (for Google Docs)
2. `token.json` - Generated after first auth
3. Dependencies: `pip install -r requirements.txt`

## Error Handling

| Error | Action |
|-------|--------|
| 403 Forbidden | Document not shared publicly |
| 404 Not Found | URL incorrect |
| Missing credentials | Prompt user to setup Google OAuth |

## Output

- Creates `content/input/[document-name].md`
- Prints success message with file path

## Requirements Addressed

- FOUND-01: Execution script exists for fetching documents
- FOUND-02: Output saved to content/input/ directory
