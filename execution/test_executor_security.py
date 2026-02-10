"""
Test script to verify executor security fixes.

Tests:
1. Path traversal protection
2. Stdin parameter passing
3. Concurrent execution limits
"""

import asyncio
import sys
from pathlib import Path
from dataclasses import dataclass

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from dispatcher.core.executor import ToolExecutor, ExecutionResult
from dispatcher.discovery.unified import UnifiedTool


async def test_path_traversal():
    """Test that path traversal attempts are blocked."""
    print("\n=== Test 1: Path Traversal Protection ===")

    execution_path = Path(__file__).parent
    executor = ToolExecutor(execution_path)

    # Create a fake tool with path traversal attempt
    malicious_tool = UnifiedTool(
        id="malicious",
        name="malicious",
        description="Malicious tool",
        triggers=[],
        source_type="directive",
        source_path="",
        execution_script="../../../etc/passwd",  # Path traversal attempt
        requires_confirmation=False
    )

    result = await executor.execute(malicious_tool, {})

    assert not result.success, "Path traversal should be blocked"
    assert "Security" in result.error, f"Expected security error, got: {result.error}"
    print(f"[PASS] Path traversal blocked: {result.error}")


async def test_stdin_parameters():
    """Test that parameters are passed via stdin."""
    print("\n=== Test 2: Stdin Parameter Passing ===")

    # Create a simple test script that reads from stdin
    test_script = Path(__file__).parent / "test_stdin_reader.py"
    test_script.write_text("""
import sys
import json

# Read parameters from stdin
if sys.stdin.isatty():
    print("ERROR: No stdin data")
    sys.exit(1)

data = sys.stdin.read()
params = json.loads(data)

print(f"Received: {params}")
print(f"Name: {params.get('name', 'unknown')}")
""")

    execution_path = Path(__file__).parent
    executor = ToolExecutor(execution_path)

    # Create a tool
    tool = UnifiedTool(
        id="test_stdin",
        name="test_stdin",
        description="Test stdin",
        triggers=[],
        source_type="directive",
        source_path="",
        execution_script="test_stdin_reader.py",
        requires_confirmation=False
    )

    # Execute with parameters
    params = {"name": "TestUser", "value": 123}
    result = await executor.execute(tool, params)

    # Cleanup
    test_script.unlink()

    assert result.success, f"Execution failed: {result.error}"
    assert "TestUser" in result.output, f"Parameter not found in output: {result.output}"
    print(f"[PASS] Parameters passed via stdin successfully")
    print(f"Output: {result.output.strip()}")


async def test_concurrent_limits():
    """Test that concurrent execution is limited."""
    print("\n=== Test 3: Concurrent Execution Limits ===")

    # Create a simple sleep script
    test_script = Path(__file__).parent / "test_sleep.py"
    test_script.write_text("""
import time
import sys
import json

# Read from stdin (even though we don't use it)
if not sys.stdin.isatty():
    data = sys.stdin.read()

print("Starting sleep...")
time.sleep(0.5)
print("Done sleeping")
""")

    execution_path = Path(__file__).parent
    executor = ToolExecutor(execution_path, max_concurrent=2)  # Limit to 2

    # Create a tool
    tool = UnifiedTool(
        id="test_sleep",
        name="test_sleep",
        description="Test sleep",
        triggers=[],
        source_type="directive",
        source_path="",
        execution_script="test_sleep.py",
        requires_confirmation=False
    )

    # Launch 4 concurrent executions
    import time
    start_time = time.time()

    tasks = [executor.execute(tool, {}) for _ in range(4)]
    results = await asyncio.gather(*tasks)

    elapsed = time.time() - start_time

    # Cleanup
    test_script.unlink()

    # With max_concurrent=2, 4 tasks should take ~1 second (2 batches of 0.5s)
    # Without limits, it would take ~0.5 seconds (all parallel)
    assert all(r.success for r in results), "Some executions failed"
    assert elapsed >= 0.9, f"Tasks completed too quickly ({elapsed:.2f}s), semaphore may not be working"
    print(f"[PASS] Concurrent execution limited (took {elapsed:.2f}s for 4 tasks with limit=2)")


async def test_process_cleanup():
    """Test that processes are cleaned up on timeout."""
    print("\n=== Test 4: Process Cleanup on Timeout ===")

    # Create a script that hangs
    test_script = Path(__file__).parent / "test_hang.py"
    test_script.write_text("""
import time
import sys

# Read from stdin (even though we don't use it)
if not sys.stdin.isatty():
    data = sys.stdin.read()

print("Starting infinite loop...")
while True:
    time.sleep(1)
""")

    execution_path = Path(__file__).parent
    executor = ToolExecutor(execution_path, timeout=1)  # 1 second timeout

    # Create a tool
    tool = UnifiedTool(
        id="test_hang",
        name="test_hang",
        description="Test hang",
        triggers=[],
        source_type="directive",
        source_path="",
        execution_script="test_hang.py",
        requires_confirmation=False
    )

    # Execute - should timeout
    result = await executor.execute(tool, {})

    # Cleanup
    test_script.unlink()

    assert not result.success, "Should have failed due to timeout"
    assert result.error is not None, "Error should not be None"
    assert "timed out" in result.error.lower(), f"Expected timeout error, got: {result.error}"
    print(f"[PASS] Timeout handled correctly: {result.error}")


async def main():
    """Run all tests."""
    print("Testing Executor Security Fixes")
    print("=" * 50)

    try:
        await test_path_traversal()
        await test_stdin_parameters()
        await test_concurrent_limits()
        await test_process_cleanup()

        print("\n" + "=" * 50)
        print("[SUCCESS] All tests passed!")
        print("=" * 50)

    except AssertionError as e:
        print(f"\n[FAILED] Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
