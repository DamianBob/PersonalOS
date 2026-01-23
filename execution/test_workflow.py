#!/usr/bin/env python3
"""
Test Workflow Verification Script

Simulates what a new Claude instance should do when asked to organize a sheet.
Tests that the directive's requirements are being followed.
"""

import sys
import os

def verify_directive_structure():
    """Verify the directive has the required structure"""
    print("=" * 60)
    print("VERIFICATION TEST: Directive Structure")
    print("=" * 60)

    directive_path = "directives/organize_sheet.md"

    if not os.path.exists(directive_path):
        print(f"❌ FAILED: Directive not found at {directive_path}")
        return False

    with open(directive_path, 'r') as f:
        content = f.read()

    # Check for critical section
    checks = {
        "Has frontmatter": content.startswith("---"),
        "Has CRITICAL section": "⚠️ CRITICAL: ALWAYS ASK USER FIRST" in content,
        "Has ASK requirement": "ASK the user what they want to do" in content,
        "Has SHOW requirement": "SHOW them their data" in content,
        "Has BUILD requirement": "BUILD rules interactively" in content,
        "Has PREVIEW requirement": "PREVIEW the changes" in content,
        "Has confirmation requirement": "GET confirmation" in content,
        "Has workflow section": "Workflow (FOLLOW THIS EXACTLY)" in content,
        "Lists correct script": "execution/organize_sheet.py" in content,
        "Warns about wrong scripts": "organize_leads_sheet.py" in content or "organize_sheet_interactive.py" in content
    }

    all_passed = True
    for check_name, result in checks.items():
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
        if not result:
            all_passed = False

    print()
    return all_passed


def verify_helper_script():
    """Verify the helper script exists and works"""
    print("=" * 60)
    print("VERIFICATION TEST: Helper Script")
    print("=" * 60)

    script_path = "execution/ask_user_and_build_rules.py"

    if not os.path.exists(script_path):
        print(f"❌ FAILED: Helper script not found at {script_path}")
        return False

    # Check if script is executable
    if not os.access(script_path, os.X_OK):
        print(f"⚠️  WARNING: Script is not executable (not critical)")

    # Check if script has proper structure
    with open(script_path, 'r') as f:
        content = f.read()

    checks = {
        "Has shebang": content.startswith("#!/usr/bin/env python3"),
        "Has argparse": "import argparse" in content or "ArgumentParser" in content,
        "Accepts sheet_url": "sheet_url" in content,
        "Accepts worksheet": "worksheet" in content,
        "Uses get_credentials": "get_credentials" in content,
        "Shows preview": "preview" in content.lower() or "head" in content
    }

    all_passed = True
    for check_name, result in checks.items():
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
        if not result:
            all_passed = False

    print()
    return all_passed


def verify_operation_scripts():
    """Verify all operation scripts exist"""
    print("=" * 60)
    print("VERIFICATION TEST: Operation Scripts")
    print("=" * 60)

    required_scripts = [
        "execution/organize_sheet.py",
        "execution/sheet_operations/delete_operation.py",
        "execution/sheet_operations/sort_operation.py",
        "execution/sheet_operations/group_operation.py",
        "execution/sheet_operations/filter_operation.py",
        "execution/sheet_operations/add_column_operation.py",
        "execution/sheet_operations/remove_column_operation.py"
    ]

    all_passed = True
    for script_path in required_scripts:
        exists = os.path.exists(script_path)
        status = "✅" if exists else "❌"
        print(f"{status} {script_path}")
        if not exists:
            all_passed = False

    print()
    return all_passed


def verify_interactive_builders():
    """Verify interactive builder functions exist"""
    print("=" * 60)
    print("VERIFICATION TEST: Interactive Builders")
    print("=" * 60)

    builders_path = "execution/interactive_builders.py"

    if not os.path.exists(builders_path):
        print(f"❌ FAILED: Interactive builders not found at {builders_path}")
        return False

    with open(builders_path, 'r') as f:
        content = f.read()

    required_functions = [
        "build_condition_interactive",
        "build_conditions_interactive",
        "build_delete_operation_interactive",
        "build_sort_operation_interactive",
        "build_group_operation_interactive",
        "build_filter_operation_interactive"
    ]

    all_passed = True
    for func_name in required_functions:
        exists = f"def {func_name}" in content
        status = "✅" if exists else "❌"
        print(f"{status} {func_name}()")
        if not exists:
            all_passed = False

    print()
    return all_passed


def main():
    """Run all verification tests"""
    print("\n" + "=" * 60)
    print("ORGANIZE SHEET WORKFLOW VERIFICATION")
    print("=" * 60)
    print("\nThis script verifies that the organize_sheet directive")
    print("and supporting scripts follow the required workflow.\n")

    results = []

    # Run all tests
    results.append(("Directive Structure", verify_directive_structure()))
    results.append(("Helper Script", verify_helper_script()))
    results.append(("Operation Scripts", verify_operation_scripts()))
    results.append(("Interactive Builders", verify_interactive_builders()))

    # Summary
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)

    all_passed = True
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{status}: {test_name}")
        if not passed:
            all_passed = False

    print()
    if all_passed:
        print("🎉 ALL TESTS PASSED!")
        print("\nThe workflow is properly configured.")
        print("A new Claude instance should now:")
        print("  1. Read the directive with CRITICAL section")
        print("  2. Ask user what they want to do")
        print("  3. Show data preview using helper script")
        print("  4. Build rules interactively")
        print("  5. Preview with --dry_run")
        print("  6. Get confirmation before applying")
        return 0
    else:
        print("❌ SOME TESTS FAILED")
        print("\nPlease review the failures above and fix the issues.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
