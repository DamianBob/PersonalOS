---
description: Fetch and convert web documents to markdown for processing
triggers:
  - "fetch this document"
  - "grab this lead magnet"
  - "download this pdf"
  - "get this article"
  - "import from url"
inputs: URL of document to fetch
outputs: Markdown file saved to content/input/[filename].md
---

# Fetch Lead Magnet Directive

Download and convert web documents (PDFs, articles, Google Docs) to markdown for content repurposing.

## Prerequisites

- URL to document
- `execution/fetch_doc.py` script exists
- Dependencies installed: `pip install -r requirements.txt`

## Workflow

### Step 1: Validate URL

Supported sources:
- PDF files (direct links)
- Google Docs (public or shared)
- Web articles (HTML pages)
- Notion pages (public)

### Step 2: Execute Fetch Script

```bash
python execution/fetch_doc.py <url>
```

Output will be saved to `content/input/[filename].md`

The script handles:
- PDF extraction
- Google Docs API conversion
- HTML to markdown conversion
- Cleaning and formatting

### Step 3: Verify Output

Check that:
- File was created in `content/input/` directory
- Content is properly formatted markdown
- Headers, lists, and structure preserved

### Step 4: Report

Print:
- Source URL
- Output file path
- Word count
- Ready for `/repurpose` command

## Execution Script

Primary: `execution/fetch_doc.py`

## Error Handling

| Error | Resolution |
|-------|------------|
| 403 Forbidden | Document not public, ask user to share |
| 404 Not Found | URL incorrect, verify and retry |
| PDF extraction failed | Try alternative PDF library |
| Rate limited | Wait and retry |

## Success Criteria

- [ ] Document fetched successfully
- [ ] Converted to clean markdown
- [ ] Saved to content/input/ directory
- [ ] Ready for repurposing

---

## Changelog
- 2026-01-19: Initial directive created
