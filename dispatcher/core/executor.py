"""
Tool Executor

Executes tools by running their associated scripts or internal handlers.
"""

import asyncio
import subprocess
import json
import platform
from pathlib import Path
from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass

from ..discovery.unified import UnifiedTool

# Try to import resource for Unix systems
try:
    import resource
    HAS_RESOURCE = True
except ImportError:
    HAS_RESOURCE = False

# Try to import psutil for cross-platform resource limits
try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False


@dataclass
class ExecutionResult:
    """Result from executing a tool."""
    success: bool
    output: str
    error: Optional[str] = None
    return_code: int = 0


class ToolExecutor:
    """
    Executes tools by running their associated Python scripts or internal handlers.

    Handles:
    - Script execution with parameters (directives)
    - Internal tool handler execution
    - Timeout management
    - Output capture
    """

    def __init__(self, execution_path: Path, timeout: int = 300, max_concurrent: int = 3):
        """
        Initialize the executor.

        Args:
            execution_path: Path to execution/ folder
            timeout: Default execution timeout in seconds
            max_concurrent: Maximum concurrent script executions (default: 3)
        """
        self.execution_path = execution_path
        self.timeout = timeout
        self._internal_tool_registry = None
        self._execution_semaphore = asyncio.Semaphore(max_concurrent)

    def set_internal_tool_registry(self, registry):
        """
        Set the internal tool registry for executing internal tools.

        Args:
            registry: InternalToolRegistry instance
        """
        self._internal_tool_registry = registry

    async def execute(
        self,
        tool: UnifiedTool,
        parameters: Dict[str, Any],
        timeout: Optional[int] = None
    ) -> ExecutionResult:
        """
        Execute a tool with the given parameters.

        Args:
            tool: UnifiedTool to execute
            parameters: Parameters to pass to the script/handler
            timeout: Optional timeout override

        Returns:
            ExecutionResult with output or error
        """
        # Handle internal tools
        if tool.source_type == "internal":
            return await self._execute_internal_tool(tool, parameters)

        # Handle skill/directive tools with execution scripts
        if not tool.execution_script:
            return ExecutionResult(
                success=False,
                output="",
                error=f"Tool {tool.name} has no execution script defined"
            )

        # Security: Validate script path to prevent path traversal
        script_path = (self.execution_path / tool.execution_script).resolve()
        if not script_path.is_relative_to(self.execution_path.resolve()):
            return ExecutionResult(
                success=False,
                output="",
                error="Security: script path escapes execution directory"
            )

        if not script_path.exists():
            return ExecutionResult(
                success=False,
                output="",
                error=f"Script not found: {script_path}"
            )

        # Build command (no parameters on CLI)
        cmd = ["python", str(script_path)]

        # Run in executor with semaphore to limit concurrency
        timeout_val = timeout or self.timeout

        async with self._execution_semaphore:
            try:
                result = await asyncio.wait_for(
                    self._run_subprocess(cmd, parameters),
                    timeout=timeout_val
                )
                return result
            except asyncio.TimeoutError:
                return ExecutionResult(
                    success=False,
                    output="",
                    error=f"Execution timed out after {timeout_val} seconds"
                )

    async def _execute_internal_tool(
        self,
        tool: UnifiedTool,
        parameters: Dict[str, Any]
    ) -> ExecutionResult:
        """
        Execute an internal tool by calling its handler.

        Args:
            tool: UnifiedTool with source_type="internal"
            parameters: Parameters to pass to the handler

        Returns:
            ExecutionResult
        """
        if not self._internal_tool_registry:
            return ExecutionResult(
                success=False,
                output="",
                error="Internal tool registry not configured"
            )

        try:
            result = await self._internal_tool_registry.execute(tool.id, parameters)
            return ExecutionResult(
                success=True,
                output=result,
                return_code=0
            )
        except Exception as e:
            return ExecutionResult(
                success=False,
                output="",
                error=f"Internal tool execution failed: {str(e)}"
            )

    async def _run_subprocess(self, cmd: list, parameters: Optional[Dict[str, Any]] = None) -> ExecutionResult:
        """
        Run a subprocess asynchronously with resource limits.

        Args:
            cmd: Command and arguments
            parameters: Optional parameters to pass via stdin

        Returns:
            ExecutionResult
        """
        proc = None
        try:
            # Prepare stdin data if parameters provided
            stdin_data = None
            if parameters:
                stdin_data = json.dumps(parameters).encode('utf-8')

            # Create subprocess with resource limits
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdin=asyncio.subprocess.PIPE if stdin_data else None,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=str(self.execution_path.parent),
                preexec_fn=self._set_resource_limits if platform.system() != 'Windows' else None
            )

            # Send parameters via stdin (more secure than CLI args)
            if stdin_data:
                stdout, stderr = await proc.communicate(stdin_data)
            else:
                stdout, stderr = await proc.communicate()

            stdout_str = stdout.decode('utf-8', errors='replace')
            stderr_str = stderr.decode('utf-8', errors='replace')

            if proc.returncode == 0:
                return ExecutionResult(
                    success=True,
                    output=stdout_str,
                    return_code=0
                )
            else:
                return ExecutionResult(
                    success=False,
                    output=stdout_str,
                    error=stderr_str or f"Script exited with code {proc.returncode}",
                    return_code=proc.returncode or 1
                )

        except asyncio.CancelledError:
            # Handle timeout/cancellation: kill process and cleanup
            if proc and proc.returncode is None:
                try:
                    proc.kill()
                    await proc.wait()
                except Exception:
                    pass  # Process already terminated
            raise  # Re-raise to propagate cancellation

        except Exception as e:
            # Cleanup: kill process if still running
            if proc and proc.returncode is None:
                try:
                    proc.kill()
                    await proc.wait()
                except Exception:
                    pass  # Process already terminated

            return ExecutionResult(
                success=False,
                output="",
                error=str(e)
            )

    def _set_resource_limits(self):
        """
        Set resource limits for subprocess (Unix only).

        Limits:
        - Memory: 512MB
        - CPU time: 300 seconds
        """
        if not HAS_RESOURCE:
            return

        try:
            # Limit memory to 512MB
            memory_limit = 512 * 1024 * 1024  # 512MB in bytes
            resource.setrlimit(resource.RLIMIT_AS, (memory_limit, memory_limit))

            # Limit CPU time to 300 seconds
            resource.setrlimit(resource.RLIMIT_CPU, (300, 300))
        except Exception:
            # If setting limits fails, continue without them
            pass

