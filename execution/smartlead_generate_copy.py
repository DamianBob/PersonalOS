"""
SmartLead AI Copy Generator

Generates plain-text cold email sequences using Claude based on:
- Campaign description and context
- Example campaigns provided by user
- Target audience and value proposition

Output: Structured email sequences ready for smartlead_create_campaign.py

Usage:
    python3 execution/smartlead_generate_copy.py \
        --campaign_description "Outreach to tech startup CTOs offering API security audit" \
        --target_audience "CTOs of Series A tech startups" \
        --value_proposition "Free API security audit worth $5000" \
        --num_followups 2 \
        --tone "professional but friendly"

Optional:
    --followup_delays "3,5" (comma-separated days, default: 3,5)
    --examples_path "path/to/examples.json" (default: execution/templates/smartlead_example_campaigns.json)
"""

import os
import sys
import json
import argparse
import logging
import re
from pathlib import Path
from datetime import datetime

import anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("smartlead-copy-gen")

# Constants
DEFAULT_EXAMPLES_PATH = Path(__file__).parent / "templates" / "smartlead_example_campaigns.json"
DEFAULT_MODEL = "claude-opus-4-5-20251101"


def load_example_campaigns(examples_path: Path) -> dict:
    """Load example campaigns from JSON file."""
    if not examples_path.exists():
        logger.error(f"Examples file not found at {examples_path}")
        logger.error("Please create this file with 2-3 example campaigns before using AI mode.")
        sys.exit(1)

    try:
        with open(examples_path, 'r') as f:
            data = json.load(f)
            examples = data.get("examples", [])
            if not examples:
                logger.error("No examples found in the examples file.")
                logger.error("Please add at least 2-3 successful campaign examples.")
                sys.exit(1)
            return data
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in examples file: {e}")
        sys.exit(1)


def format_examples_for_prompt(examples: list[dict]) -> str:
    """Format example campaigns for the Claude prompt."""
    formatted = []

    for i, ex in enumerate(examples, 1):
        campaign_text = f"EXAMPLE {i}: {ex['campaign_name']}\n"
        campaign_text += f"Target Audience: {ex['context']['target_audience']}\n"
        campaign_text += f"Value Proposition: {ex['context']['value_proposition']}\n"
        campaign_text += f"Tone: {ex['context']['tone']}\n"
        campaign_text += f"Industry: {ex['context'].get('industry', 'N/A')}\n\n"

        for seq in ex['sequences']:
            campaign_text += f"Email #{seq['seq_number']} (Delay: {seq['delay_days']} days)\n"
            campaign_text += f"Subject: {seq['subject']}\n"
            campaign_text += f"Body:\n{seq['body']}\n\n"

        if 'performance' in ex and ex['performance'].get('notes'):
            campaign_text += f"Performance Notes: {ex['performance']['notes']}\n"

        campaign_text += "\n" + "="*80 + "\n\n"
        formatted.append(campaign_text)

    return "".join(formatted)


def generate_email_copy(
    campaign_description: str,
    target_audience: str,
    value_proposition: str,
    num_followups: int,
    followup_delays: list[int],
    tone: str,
    examples_data: dict
) -> list[dict]:
    """
    Use Claude to generate email sequences based on examples and campaign context.

    Returns:
        list[dict]: Email sequences in format:
        [
            {
                "seq_number": 1,
                "subject": "...",
                "body": "...",
                "delay_days": 0
            },
            ...
        ]
    """
    # Validate API key
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        logger.error("ANTHROPIC_API_KEY not found in .env file")
        logger.error("Please add your Anthropic API key to the .env file")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)

    examples_text = format_examples_for_prompt(examples_data["examples"])

    # Build the delay structure
    total_emails = 1 + num_followups
    if len(followup_delays) < num_followups:
        # Pad with last delay value if needed
        followup_delays = followup_delays + [followup_delays[-1]] * (num_followups - len(followup_delays))

    delays_structure = "Email 1: delay 0 days (initial email)\n"
    for i in range(num_followups):
        delays_structure += f"Email {i+2}: delay {followup_delays[i]} days after previous email\n"

    system_prompt = """You are an expert cold email copywriter specializing in plain-text outreach with deep knowledge of email deliverability.

CRITICAL SPAM AVOIDANCE RULES (deliverability killers):
- NEVER use: ROI, pricing, "free trial", "act now", "limited time", "guarantee", "click here"
- NEVER use: ALL CAPS, excessive punctuation (!!!, ???), urgency language
- NEVER use: industry jargon (TCO, MTTR, "best in class", "cutting edge", "synergy")
- NEVER use: "our solution", "our product", "we offer", "features include"
- NEVER use: "buy now", "schedule a call" (use "can I send you" instead)
- AVOID: ROI mentions (15% decrease), product pitches (57% reply reduction)

APPROVED HIGH-PERFORMING PATTERNS:
- Pattern recognition: "Most agencies discover...", "Agencies at your scale..."
- Interest CTAs (30% success): "Can I send you", "Worth exploring", "Want me to send it over"
- Social proof (41% boost): "Similar to [Company]", "Other agencies we work with"
- Specific metrics: "10-20% of leads", "under 5 minutes", "takes two minutes"
- Personalization (20% boost): "I noticed", "I saw that", "I came across"
- Soft openings (24% boost): "Hope this finds you well", "Quick question about"

COPY REQUIREMENTS:
- Plain text only (no HTML, no formatting)
- 50-125 words total per email
- 3rd-grade reading level (15 words/sentence max, avoid 3+ syllable words)
- Short paragraphs (2-3 lines max) with line breaks
- One CTA maximum (interest-based, not meeting request)
- Personalization variables: {{first_name}}, {{last_name}}, {{company_name}}
- Subject lines: Under 50 chars, title case, no punctuation, company/name personalization
- Empty subject on Email 2 = threaded reply (safe pattern)
- New subject on Email 3 = breakup with new thread

DELIVERABILITY BEST PRACTICES:
- No links in initial email (follow-ups only)
- No images, attachments, or HTML
- Professional signature only (name + company)
- Active voice, not passive
- Remove adverbs (-ly words)

Study the examples provided carefully. Match the tone, structure, and personalization approach while strictly following all spam avoidance rules above."""

    user_prompt = f"""Generate a {total_emails}-email cold outreach sequence based on the following:

CAMPAIGN CONTEXT:
- Description: {campaign_description}
- Target Audience: {target_audience}
- Value Proposition: {value_proposition}
- Desired Tone: {tone}

EMAIL STRUCTURE:
{delays_structure}

EXAMPLE CAMPAIGNS TO LEARN FROM:
{examples_text}

REQUIREMENTS:
1. Generate {total_emails} emails total (1 initial + {num_followups} follow-ups)
2. Use ONLY plain text (no HTML tags, no bold, no italics)
3. Include personalization variables where natural: {{{{first_name}}}}, {{{{company_name}}}}, etc.
4. Follow-up emails can have empty subject lines (creates threaded reply) or new subject lines (starts new thread)
5. Keep emails concise (5-10 sentences max)
6. Match the tone and style from the examples
7. Focus on value, not features
8. End with a soft CTA (question or low-commitment ask)

OUTPUT FORMAT (valid JSON only):
{{
  "sequences": [
    {{
      "seq_number": 1,
      "subject": "Subject line here",
      "body": "Email body here...",
      "delay_days": 0
    }},
    {{
      "seq_number": 2,
      "subject": "",
      "body": "Follow-up body...",
      "delay_days": 3
    }}
  ]
}}

Generate the JSON now:"""

    logger.info("Calling Claude Opus 4.5 to generate email copy...")
    logger.info(f"Generating {total_emails} email sequence...")

    response_text = ""  # Initialize to prevent undefined variable error
    max_retries = 3
    last_error = None

    for attempt in range(max_retries):
        try:
            response = client.messages.create(
                model=DEFAULT_MODEL,
                max_tokens=16000,
                thinking={
                    "type": "enabled",
                    "budget_tokens": 10000
                },
                messages=[
                    {"role": "user", "content": user_prompt}
                ],
                system=system_prompt
            )

            # Log token usage and estimated cost
            input_tokens = response.usage.input_tokens
            output_tokens = response.usage.output_tokens
            # Opus 4.5 pricing: ~$15/1M input, ~$75/1M output (approximate)
            estimated_cost = (input_tokens / 1_000_000 * 15) + (output_tokens / 1_000_000 * 75)
            logger.info(f"API call successful - Input: {input_tokens}, Output: {output_tokens}, Est. cost: ${estimated_cost:.4f}")

            # Extract the text response (skip thinking blocks)
            response_text = ""
            for block in response.content:
                if block.type == "text":
                    response_text += block.text

            # Parse JSON from response using regex
            # Claude might wrap it in markdown code blocks
            json_match = re.search(r'```(?:json)?\s*([\s\S]*?)```', response_text)
            if json_match:
                response_text = json_match.group(1)
            response_text = response_text.strip()

            result = json.loads(response_text)
            sequences = result.get("sequences", [])
            break  # Success, exit retry loop

        except anthropic.APIError as e:
            last_error = e
            logger.warning(f"Attempt {attempt + 1}/{max_retries} failed: API error - {e}")
            if attempt < max_retries - 1:
                import time
                time.sleep(2 ** attempt)  # Exponential backoff
            continue
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Claude's response as JSON: {e}")
            logger.error(f"Response text: {response_text[:500]}")
            sys.exit(1)
    else:
        # All retries failed
        logger.error(f"All {max_retries} attempts failed. Last error: {last_error}")
        sys.exit(1)

    if not sequences:
        logger.error("Claude returned no sequences")
        sys.exit(1)

    if len(sequences) != total_emails:
        logger.warning(f"Expected {total_emails} emails, got {len(sequences)}")

    logger.info(f"Successfully generated {len(sequences)} email sequences")
    return sequences


def main():
    """Main function to generate AI email copy from command-line arguments."""
    parser = argparse.ArgumentParser(description="Generate cold email copy using Claude AI")
    parser.add_argument("--campaign_description", required=True, help="Brief campaign description")
    parser.add_argument("--target_audience", required=True, help="Who you're targeting")
    parser.add_argument("--value_proposition", required=True, help="What you're offering")
    parser.add_argument("--num_followups", type=int, default=2, help="Number of follow-up emails (default: 2)")
    parser.add_argument("--tone", default="professional but friendly", help="Desired tone")
    parser.add_argument("--followup_delays", default="3,5", help="Comma-separated days between follow-ups (default: 3,5)")
    parser.add_argument("--examples_path", help=f"Path to examples JSON (default: {DEFAULT_EXAMPLES_PATH})")
    parser.add_argument("--output", help="Output JSON file path (optional, prints to stdout if not provided)")
    parser.add_argument("--thinking_budget", type=int, default=10000, help="Thinking budget tokens for Claude (default: 10000)")

    args = parser.parse_args()

    # Validate required string inputs
    if not args.campaign_description.strip():
        logger.error("campaign_description cannot be empty")
        sys.exit(1)
    if not args.target_audience.strip():
        logger.error("target_audience cannot be empty")
        sys.exit(1)
    if not args.value_proposition.strip():
        logger.error("value_proposition cannot be empty")
        sys.exit(1)

    # Parse follow-up delays
    try:
        followup_delays = [int(d.strip()) for d in args.followup_delays.split(",")]
    except ValueError:
        logger.error("Invalid followup_delays format. Use comma-separated numbers (e.g., '3,5')")
        sys.exit(1)

    # Determine examples path
    examples_path = Path(args.examples_path) if args.examples_path else DEFAULT_EXAMPLES_PATH

    # Load examples
    logger.info(f"Loading example campaigns from {examples_path}")
    examples_data = load_example_campaigns(examples_path)
    logger.info(f"Loaded {len(examples_data['examples'])} example campaigns")

    # Generate copy
    sequences = generate_email_copy(
        campaign_description=args.campaign_description,
        target_audience=args.target_audience,
        value_proposition=args.value_proposition,
        num_followups=args.num_followups,
        followup_delays=followup_delays,
        tone=args.tone,
        examples_data=examples_data
    )

    # Format output
    output_data = {
        "generated_at": datetime.now().isoformat(),
        "campaign_context": {
            "description": args.campaign_description,
            "target_audience": args.target_audience,
            "value_proposition": args.value_proposition,
            "tone": args.tone
        },
        "sequences": sequences
    }

    # Write or print output
    if args.output:
        output_path = Path(args.output)
        with open(output_path, 'w') as f:
            json.dump(output_data, f, indent=2)
        logger.info(f"Generated copy saved to {output_path}")
    else:
        print(json.dumps(output_data, indent=2))

    # Display preview
    logger.info("\n" + "="*80)
    logger.info("GENERATED EMAIL SEQUENCES PREVIEW")
    logger.info("="*80)
    for seq in sequences:
        logger.info(f"\nEmail #{seq['seq_number']} (Delay: {seq['delay_days']} days)")
        logger.info(f"Subject: {seq['subject']}")
        logger.info(f"Body:\n{seq['body'][:200]}..." if len(seq['body']) > 200 else f"Body:\n{seq['body']}")
    logger.info("\n" + "="*80)
    logger.info("✓ Copy generation complete! Review and edit as needed before creating campaign.")


if __name__ == "__main__":
    main()
