#!/usr/bin/env python3
"""
Demo: Fuzzy Matching for Typos

Shows how the dispatcher now handles typos in calendar queries.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dispatcher.discovery.semantic_matcher import fuzzy_substring_match


def demo():
    """Demonstrate fuzzy matching with typos."""
    print("=" * 70)
    print("FUZZY MATCHING DEMO")
    print("=" * 70)
    print()
    print("Before: Exact substring matching (brittle)")
    print("After:  Fuzzy matching (handles typos)")
    print()
    print("=" * 70)
    print()

    # Demo cases showing typos
    demos = [
        {
            "query": "Do i have anything scheduler for today?",
            "trigger": "scheduled",
            "typo": "scheduler vs scheduled",
            "explanation": "User typed 'scheduler' instead of 'scheduled'"
        },
        {
            "query": "whats on my calander",
            "trigger": "calendar",
            "typo": "calander vs calendar",
            "explanation": "Common typo: swapped 'a' and 'e'"
        },
        {
            "query": "any meetins today",
            "trigger": "meetings",
            "typo": "meetins vs meetings",
            "explanation": "Missing 'g' in meetings"
        },
        {
            "query": "do i have a schedule today",
            "trigger": "scheduled",
            "typo": "schedule vs scheduled",
            "explanation": "Word variation (not technically a typo)"
        }
    ]

    for i, demo in enumerate(demos, 1):
        query = demo["query"]
        trigger = demo["trigger"]
        typo = demo["typo"]
        explanation = demo["explanation"]

        # Test exact matching (old way)
        exact_match = trigger.lower() in query.lower()

        # Test fuzzy matching (new way)
        fuzzy_match = fuzzy_substring_match(trigger, query, threshold=0.75)

        print(f"Example {i}: {typo}")
        print(f"Query: \"{query}\"")
        print(f"Trigger: \"{trigger}\"")
        print(f"Issue: {explanation}")
        print()
        print(f"  Exact matching (OLD):  {'MATCH' if exact_match else 'NO MATCH'} {'' if exact_match else '<-- FAILS'}")
        print(f"  Fuzzy matching (NEW):  {'MATCH' if fuzzy_match else 'NO MATCH'} {'' if fuzzy_match else '<-- FAILS'}")
        print()
        print("=" * 70)
        print()

    print("\nCONCLUSION:")
    print()
    print("With fuzzy matching enabled, the dispatcher will:")
    print("  [OK] Handle typos automatically")
    print("  [OK] Recognize word variations (schedule vs scheduled)")
    print("  [OK] Work with natural language phrasings")
    print("  [OK] Correctly route calendar queries even with typos")
    print()
    print("Restart the dispatcher to enable fuzzy matching:")
    print("  cd dispatcher && python -m dispatcher.main")
    print()


if __name__ == "__main__":
    demo()
