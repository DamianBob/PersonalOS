#!/usr/bin/env python3
"""
Test Fuzzy Trigger Matching

Verifies that fuzzy matching handles typos, word variations, and different phrasings.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dispatcher.discovery.semantic_matcher import fuzzy_substring_match, _word_similarity


def test_fuzzy_matching():
    """Test fuzzy matching with various inputs."""
    print("=" * 60)
    print("Fuzzy Trigger Matching Test")
    print("=" * 60)
    print()

    # Test cases: (trigger, query, should_match)
    test_cases = [
        # Exact matches
        ("scheduled", "do i have anything scheduled for today?", True),
        ("calendar", "what's on my calendar", True),

        # Typos
        ("scheduled", "do i have anything scheduler for today?", True),  # scheduler vs scheduled
        ("calendar", "whats on my calander", True),  # calander vs calendar
        ("meetings", "any meetins today", True),  # meetins vs meetings

        # Word variations
        ("scheduled", "do i have a schedule for today", True),  # schedule vs scheduled
        ("events", "what events are today", True),  # events in different position

        # Different word order
        ("scheduled today", "today scheduled", True),
        ("events today", "today any events", True),

        # Should NOT match
        ("notes", "do i have anything scheduled", False),  # unrelated word
        ("calendar", "what is my password", False),  # unrelated
    ]

    print("Testing fuzzy matching:\n")
    passed = 0
    failed = 0

    for trigger, query, should_match in test_cases:
        result = fuzzy_substring_match(trigger, query, threshold=0.75)
        expected = "MATCH" if should_match else "NO MATCH"
        actual = "MATCH" if result else "NO MATCH"

        if result == should_match:
            status = "[PASS]"
            passed += 1
        else:
            status = "[FAIL]"
            failed += 1

        print(f"{status} Trigger: '{trigger}'")
        print(f"      Query: '{query}'")
        print(f"      Expected: {expected}, Got: {actual}")
        print()

    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed")

    if failed == 0:
        print("\n[SUCCESS] All fuzzy matching tests passed!")
        print("\nFuzzy matching will handle:")
        print("  - Typos (scheduler vs scheduled)")
        print("  - Word variations (schedule vs scheduled)")
        print("  - Different word orders")
        print("  - Different phrasings")
    else:
        print("\n[FAILED] Some tests failed")

    print("=" * 60)

    return failed == 0


def test_word_similarity():
    """Test word similarity calculation."""
    print("\n" + "=" * 60)
    print("Word Similarity Test")
    print("=" * 60)
    print()

    # Test cases: (word1, word2, min_expected_similarity)
    test_cases = [
        ("scheduled", "scheduler", 0.75),  # 1 letter different
        ("calendar", "calander", 0.75),    # 1 letter swap
        ("meetings", "meetins", 0.75),     # 1 letter different
        ("schedule", "scheduled", 0.75),   # suffix added
        ("events", "event", 0.75),         # suffix removed
        ("scheduled", "notes", 0.0),       # completely different
    ]

    print("Testing word similarity:\n")
    all_passed = True

    for word1, word2, min_expected in test_cases:
        similarity = _word_similarity(word1, word2)

        if min_expected > 0:
            passed = similarity >= min_expected
            status = "[PASS]" if passed else "[FAIL]"
        else:
            passed = similarity < 0.5
            status = "[PASS]" if passed else "[FAIL]"

        if not passed:
            all_passed = False

        print(f"{status} '{word1}' vs '{word2}': {similarity:.2f} (expected: {'>=' if min_expected > 0 else '<'} {min_expected:.2f})")

    print()
    print("=" * 60)
    if all_passed:
        print("[SUCCESS] Word similarity working correctly!")
    else:
        print("[FAILED] Some similarity tests failed")
    print("=" * 60)

    return all_passed


if __name__ == "__main__":
    print()

    test1 = test_word_similarity()
    test2 = test_fuzzy_matching()

    print()
    if test1 and test2:
        print("[SUCCESS] Fuzzy matching is working correctly!")
        print()
        print("The dispatcher will now handle:")
        print("  - 'do i have anything scheduler for today' (typo)")
        print("  - 'whats on my calander' (typo)")
        print("  - 'any meetins today' (typo)")
        print("  - 'do i have a schedule today' (word variation)")
        print()
        print("Restart the dispatcher to enable fuzzy matching.")
    else:
        print("[FAILED] Some tests failed")

    sys.exit(0 if (test1 and test2) else 1)
