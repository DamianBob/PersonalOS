#!/usr/bin/env python3
"""
fetch-doc.py - Fetch Google Docs content via API and save locally.

Usage:
    python fetch-doc.py <google_docs_url>

Example:
    python fetch-doc.py "https://docs.google.com/document/d/1ABC123.../edit"

Prerequisites:
    1. Enable Google Docs API in Google Cloud Console
    2. Create OAuth 2.0 credentials (Desktop app)
    3. Download credentials as credentials.json to project root
    4. Run: pip install -r requirements.txt
"""

import argparse
import os
import re
import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# OAuth scopes - read-only access to Google Docs
SCOPES = ["https://www.googleapis.com/auth/documents.readonly"]

# File paths
CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.json"
INPUT_DIR = "content/input"


def parse_url(url: str) -> str:
    """Extract document ID from Google Docs URL.

    Supports formats:
    - https://docs.google.com/document/d/DOC_ID/edit
    - https://docs.google.com/document/d/DOC_ID/view
    - https://docs.google.com/document/d/DOC_ID

    Args:
        url: Google Docs URL

    Returns:
        Document ID string

    Raises:
        ValueError: If URL format is invalid
    """
    pattern = r"docs\.google\.com/document/d/([a-zA-Z0-9_-]+)"
    match = re.search(pattern, url)

    if not match:
        raise ValueError(
            f"Invalid Google Docs URL: {url}\n"
            "Expected format: https://docs.google.com/document/d/DOC_ID/..."
        )

    return match.group(1)


def authenticate() -> Credentials:
    """Authenticate with Google using OAuth.

    Uses existing token.json if valid, otherwise initiates OAuth flow
    using credentials.json.

    Returns:
        Valid Google credentials

    Raises:
        FileNotFoundError: If credentials.json is missing
    """
    creds = None

    # Check for existing token
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    # Refresh or get new token
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_FILE):
                raise FileNotFoundError(
                    f"Error: {CREDENTIALS_FILE} not found.\n\n"
                    "To set up credentials:\n"
                    "1. Go to https://console.cloud.google.com/\n"
                    "2. Create/select a project\n"
                    "3. Enable Google Docs API (APIs & Services → Library)\n"
                    "4. Create OAuth credentials (APIs & Services → Credentials)\n"
                    "   - Type: Desktop app\n"
                    "5. Download JSON and save as credentials.json in project root"
                )

            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)

        # Save token for future runs
        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())

    return creds


def fetch_document(creds: Credentials, doc_id: str) -> dict:
    """Fetch document from Google Docs API.

    Args:
        creds: Valid Google credentials
        doc_id: Google Docs document ID

    Returns:
        Document object from API

    Raises:
        HttpError: If API request fails
    """
    service = build("docs", "v1", credentials=creds)
    document = service.documents().get(documentId=doc_id).execute()
    return document


def extract_text(document: dict) -> str:
    """Extract text content from Google Docs document structure.

    Preserves basic structure including paragraphs and headings.

    Args:
        document: Document object from Google Docs API

    Returns:
        Extracted text as markdown string
    """
    content = document.get("body", {}).get("content", [])
    text_parts = []

    for element in content:
        if "paragraph" in element:
            paragraph = element["paragraph"]
            paragraph_text = ""

            # Check for heading style
            style = paragraph.get("paragraphStyle", {})
            named_style = style.get("namedStyleType", "")

            # Extract text from paragraph elements
            for elem in paragraph.get("elements", []):
                if "textRun" in elem:
                    paragraph_text += elem["textRun"].get("content", "")

            # Apply heading formatting
            if paragraph_text.strip():
                if named_style == "HEADING_1":
                    paragraph_text = f"# {paragraph_text.strip()}\n"
                elif named_style == "HEADING_2":
                    paragraph_text = f"## {paragraph_text.strip()}\n"
                elif named_style == "HEADING_3":
                    paragraph_text = f"### {paragraph_text.strip()}\n"
                elif named_style == "HEADING_4":
                    paragraph_text = f"#### {paragraph_text.strip()}\n"
                elif named_style == "HEADING_5":
                    paragraph_text = f"##### {paragraph_text.strip()}\n"
                elif named_style == "HEADING_6":
                    paragraph_text = f"###### {paragraph_text.strip()}\n"

            text_parts.append(paragraph_text)

    return "".join(text_parts)


def sanitize_filename(title: str) -> str:
    """Convert document title to safe filename.

    Args:
        title: Document title

    Returns:
        Sanitized filename (lowercase, hyphens, no special chars)
    """
    # Remove special characters, replace spaces with hyphens
    safe = re.sub(r"[^\w\s-]", "", title)
    safe = re.sub(r"[-\s]+", "-", safe).strip("-")
    return safe.lower()[:100]  # Limit length


def save_to_file(content: str, title: str) -> Path:
    """Save content to markdown file in input directory.

    Args:
        content: Document content as string
        title: Document title (used for filename)

    Returns:
        Path to saved file
    """
    # Ensure input directory exists
    input_path = Path(INPUT_DIR)
    input_path.mkdir(exist_ok=True)

    # Create filename from title
    filename = sanitize_filename(title) + ".md"
    filepath = input_path / filename

    # Write content
    filepath.write_text(content, encoding="utf-8")

    return filepath


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Fetch Google Docs content and save locally.",
        epilog="Example: python fetch-doc.py 'https://docs.google.com/document/d/1ABC123.../edit'"
    )
    parser.add_argument(
        "url",
        help="Google Docs URL to fetch"
    )

    args = parser.parse_args()

    try:
        # Parse document ID from URL
        print(f"Parsing URL...")
        doc_id = parse_url(args.url)
        print(f"Document ID: {doc_id}")

        # Authenticate
        print("Authenticating with Google...")
        creds = authenticate()
        print("Authentication successful.")

        # Fetch document
        print("Fetching document...")
        document = fetch_document(creds, doc_id)
        title = document.get("title", "untitled")
        print(f"Document title: {title}")

        # Extract text
        print("Extracting content...")
        content = extract_text(document)

        # Save to file
        filepath = save_to_file(content, title)
        print(f"\nSuccess! Document saved to: {filepath}")
        print(f"Content length: {len(content)} characters")

    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)
    except HttpError as e:
        print(f"API Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
