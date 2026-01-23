"""
Workflow Executor

Runs Python scripts from the execution/ folder and captures their output.
"""

import asyncio
import subprocess
import re
import os
import time
from pathlib import Path
from dataclasses import dataclass
from typing import Optional, Dict, Any, Callable

from tool_discovery import ToolDefinition


@dataclass
class ExecutionResult:
    """Result of executing a workflow script."""
    success: bool
    output: Optional[str] = None
    error: Optional[str] = None
    deliverable: Optional[str] = None  # Extracted URL, file path, etc.
    execution_time: float = 0.0


class WorkflowExecutor:
    """
    Executes workflow scripts with parameter substitution and output capture.
    """

    def __init__(self, project_root: str = "/app"):
        """
        Initialize the executor.

        Args:
            project_root: Root directory of the project (for resolving script paths)
        """
        self.project_root = Path(project_root)

    async def execute(
        self,
        tool: ToolDefinition,
        parameters: Dict[str, Any],
        progress_callback: Optional[Callable[[str], Any]] = None
    ) -> ExecutionResult:
        """
        Execute a tool's script with the given parameters.

        Args:
            tool: The tool definition from discovery
            parameters: Extracted parameters from parser
            progress_callback: Optional async function to send progress updates

        Returns:
            ExecutionResult with success status, output, and deliverable
        """
        start_time = time.time()

        # Build command from template
        cmd = self._build_command(tool, parameters)

        if progress_callback:
            await progress_callback(f"Starting {tool.name}...")

        try:
            # Run the script
            process = await asyncio.create_subprocess_shell(
                cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=str(self.project_root),
                env={
                    **os.environ,
                    "PYTHONUNBUFFERED": "1",
                    "PYTHONPATH": str(self.project_root)  # CRITICAL: Scripts use relative imports (e.g., from execution.utils import...)
                }
            )

            # Stream output for long-running tasks
            stdout_lines = []
            stderr_lines = []

            async def read_stream(stream, lines, is_stderr=False):
                """Read stream line by line and optionally send progress updates."""
                while True:
                    line = await stream.readline()
                    if not line:
                        break
                    decoded = line.decode('utf-8', errors='replace').strip()
                    lines.append(decoded)

                    # Send progress updates for key milestones
                    if progress_callback and not is_stderr:
                        if any(kw in decoded.lower() for kw in [
                            "found", "scraped", "processing", "uploading",
                            "complete", "saving", "generating", "created"
                        ]):
                            # Truncate long lines
                            await progress_callback(decoded[:200])

            # Wait for completion with timeout
            try:
                await asyncio.wait_for(
                    asyncio.gather(
                        read_stream(process.stdout, stdout_lines),
                        read_stream(process.stderr, stderr_lines, is_stderr=True)
                    ),
                    timeout=tool.timeout
                )
                await process.wait()
            except asyncio.TimeoutError:
                process.kill()
                return ExecutionResult(
                    success=False,
                    error=f"Execution timed out after {tool.timeout} seconds",
                    execution_time=time.time() - start_time
                )

            stdout = "\n".join(stdout_lines)
            stderr = "\n".join(stderr_lines)

            if process.returncode != 0:
                return ExecutionResult(
                    success=False,
                    output=stdout,
                    error=stderr or f"Script exited with code {process.returncode}",
                    execution_time=time.time() - start_time
                )

            # Extract deliverable from output
            deliverable = self._extract_deliverable(tool, stdout)

            return ExecutionResult(
                success=True,
                output=stdout,
                deliverable=deliverable,
                execution_time=time.time() - start_time
            )

        except Exception as e:
            return ExecutionResult(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time
            )

    def _build_command(self, tool: ToolDefinition, parameters: Dict[str, Any]) -> str:
        """
        Build the shell command from the args template.

        Args:
            tool: Tool definition with script path and args template
            parameters: Parameter values to substitute

        Returns:
            Complete shell command ready to execute
        """
        # Start with python3 and script path
        script_path = self.project_root / tool.script

        # Ensure script exists
        if not script_path.exists():
            raise FileNotFoundError(f"Script not found: {script_path}")

        cmd = f"python3 {script_path}"

        # Apply parameters to template
        if tool.args_template:
            try:
                args = tool.args_template.format(**parameters)
                cmd = f"{cmd} {args}"
            except KeyError as e:
                raise ValueError(f"Missing parameter in template: {e}")

        return cmd

    def _extract_deliverable(self, tool: ToolDefinition, output: str) -> Optional[str]:
        """
        Extract the main deliverable (URL, file path, etc.) from script output.

        Args:
            tool: Tool definition with output pattern
            output: Script stdout

        Returns:
            Extracted deliverable string or None
        """
        if not tool.output_pattern:
            return None

        match = re.search(tool.output_pattern, output)
        if match:
            return match.group(0)

        return None
