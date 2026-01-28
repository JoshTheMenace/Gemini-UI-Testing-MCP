"""Test runner MCP tools."""

import json
from pathlib import Path
from mcp.server.fastmcp import FastMCP

from ..config import get_settings
from ..runner.executor import load_and_execute_test, validate_test_file
from ..runner.schema import TestFile


def register_runner_tools(mcp: FastMCP) -> None:
    """Register all test runner MCP tools.

    Args:
        mcp: The FastMCP server instance
    """

    @mcp.tool()
    async def run_test_file(test_path: str) -> str:
        """Execute a JSON test file and return results.

        Args:
            test_path: Path to the JSON test file

        Returns:
            Test execution results as formatted string
        """
        path = Path(test_path)

        # Try relative to tests directory if not absolute
        if not path.is_absolute():
            settings = get_settings()
            # Try current directory first
            if not path.exists():
                path = settings.tests_dir / test_path

        if not path.exists():
            return f"Error: Test file not found: {test_path}"

        try:
            result = await load_and_execute_test(path)

            # Format the result nicely
            output = [
                f"Test: {result.test_name}",
                f"Status: {result.status.upper()}",
                f"Steps: {result.passed_steps}/{result.total_steps} passed",
                f"Duration: {result.duration_ms}ms",
                "",
                "Step Results:",
            ]

            for step_result in result.step_results:
                status_icon = {
                    "passed": "✓",
                    "failed": "✗",
                    "error": "!",
                    "skipped": "-",
                }.get(step_result.status, "?")

                step_line = f"  {status_icon} Step {step_result.step_index + 1}: {step_result.action}"
                if step_result.message:
                    step_line += f" - {step_result.message}"
                output.append(step_line)

                # Add details for failures
                if step_result.status == "failed" and step_result.details:
                    if "details" in step_result.details:
                        output.append(f"    Details: {step_result.details['details'][:500]}")

            return "\n".join(output)

        except Exception as e:
            return f"Error executing test: {e}"

    @mcp.tool()
    async def list_test_files(directory: str | None = None) -> str:
        """List available test files in the tests directory.

        Args:
            directory: Optional subdirectory to list

        Returns:
            List of test files found
        """
        settings = get_settings()
        search_dir = settings.tests_dir

        if directory:
            search_dir = search_dir / directory

        if not search_dir.exists():
            return f"Directory not found: {search_dir}"

        test_files = list(search_dir.glob("**/*.json"))

        if not test_files:
            return f"No test files found in {search_dir}"

        output = [f"Test files in {search_dir}:", ""]

        for test_file in sorted(test_files):
            rel_path = test_file.relative_to(settings.tests_dir)

            # Try to get test name from file
            try:
                with open(test_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                name = data.get("name", "Unnamed")
                steps = len(data.get("steps", []))
                output.append(f"  {rel_path}")
                output.append(f"    Name: {name}")
                output.append(f"    Steps: {steps}")
            except Exception:
                output.append(f"  {rel_path} (invalid or unreadable)")

        return "\n".join(output)

    @mcp.tool()
    async def validate_test_schema(test_path: str) -> str:
        """Validate a test file schema without executing it.

        Args:
            test_path: Path to the JSON test file

        Returns:
            Validation result with any errors found
        """
        path = Path(test_path)

        # Try relative to tests directory if not absolute
        if not path.is_absolute():
            settings = get_settings()
            if not path.exists():
                path = settings.tests_dir / test_path

        if not path.exists():
            return f"Error: Test file not found: {test_path}"

        is_valid, message, test = validate_test_file(path)

        if is_valid and test:
            output = [
                f"Validation: PASSED",
                f"File: {path}",
                "",
                f"Test Name: {test.name}",
                f"Description: {test.description or 'None'}",
                f"Base URL: {test.baseUrl or 'None'}",
                f"Browser: {test.browser.type} (headless={test.browser.headless})",
                f"Viewport: {test.browser.viewport.width}x{test.browser.viewport.height}",
                f"Steps: {len(test.steps)}",
                "",
                "Step Summary:",
            ]

            for idx, step in enumerate(test.steps):
                step_desc = f"  {idx + 1}. {step.action}"
                if step.selector:
                    step_desc += f" ({step.selector})"
                elif step.url:
                    step_desc += f" ({step.url})"
                elif step.prompt:
                    step_desc += f" ({step.prompt[:50]}...)" if len(step.prompt) > 50 else f" ({step.prompt})"
                output.append(step_desc)

            return "\n".join(output)
        else:
            return f"Validation: FAILED\n\nError: {message}"

    @mcp.tool()
    async def create_test_template(
        name: str,
        base_url: str,
        output_path: str | None = None,
    ) -> str:
        """Create a basic test file template.

        Args:
            name: Name for the test
            base_url: Base URL for the test
            output_path: Optional output path (defaults to tests/<name>.json)

        Returns:
            Path to created template or the template content
        """
        template = {
            "name": name,
            "description": f"Test for {name}",
            "baseUrl": base_url,
            "browser": {
                "type": "chromium",
                "headless": True,
                "viewport": {"width": 1280, "height": 720},
            },
            "steps": [
                {"action": "navigate", "url": "/"},
                {"action": "screenshot", "name": "initial-page"},
                {
                    "action": "assert_visual",
                    "prompt": "Verify the page has loaded successfully with expected content",
                },
            ],
        }

        if output_path:
            path = Path(output_path)
        else:
            settings = get_settings()
            safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in name.lower())
            path = settings.tests_dir / f"{safe_name}.json"

        # Ensure parent directory exists
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w", encoding="utf-8") as f:
            json.dump(template, f, indent=2)

        return f"Test template created: {path}\n\nTemplate:\n{json.dumps(template, indent=2)}"
