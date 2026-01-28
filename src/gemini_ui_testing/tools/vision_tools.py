"""Gemini vision analysis MCP tools."""

from pathlib import Path
from mcp.server.fastmcp import FastMCP

from ..vision.client import get_gemini_client
from ..vision.prompts import PromptTemplates
from ..browser.media import MediaCapture
from ..config import get_settings


def register_vision_tools(mcp: FastMCP) -> None:
    """Register all vision-related MCP tools.

    Args:
        mcp: The FastMCP server instance
    """

    @mcp.tool()
    async def analyze_screenshot(
        prompt: str,
        screenshot_path: str | None = None,
    ) -> str:
        """Analyze a screenshot with Gemini vision.

        If no screenshot_path is provided, takes a new screenshot of the current page.

        Args:
            prompt: Question or analysis prompt for Gemini
            screenshot_path: Optional path to existing screenshot

        Returns:
            Gemini's analysis of the screenshot
        """
        if screenshot_path:
            path = Path(screenshot_path)
            if not path.exists():
                return f"Error: Screenshot not found at {screenshot_path}"
        else:
            path = await MediaCapture.take_screenshot(name="analyze")

        client = get_gemini_client()
        analysis = await client.analyze_image(path, prompt)
        return analysis

    @mcp.tool()
    async def analyze_video(video_path: str, prompt: str) -> str:
        """Analyze a video recording with Gemini vision.

        Args:
            video_path: Path to the video file
            prompt: Question or analysis prompt for Gemini

        Returns:
            Gemini's analysis of the video
        """
        path = Path(video_path)
        if not path.exists():
            return f"Error: Video not found at {video_path}"

        client = get_gemini_client()
        analysis = await client.analyze_video(path, prompt)
        return analysis

    @mcp.tool()
    async def compare_screenshots(
        baseline_path: str,
        current_path: str | None = None,
        prompt: str | None = None,
    ) -> str:
        """Compare two screenshots for visual differences.

        If current_path is not provided, takes a new screenshot of the current page.

        Args:
            baseline_path: Path to the baseline screenshot
            current_path: Optional path to current screenshot (or captures new one)
            prompt: Optional custom comparison prompt

        Returns:
            Gemini's comparison analysis
        """
        baseline = Path(baseline_path)
        if not baseline.exists():
            # Try artifacts directory
            settings = get_settings()
            baseline = settings.artifacts_dir / baseline_path
            if not baseline.exists():
                return f"Error: Baseline screenshot not found at {baseline_path}"

        if current_path:
            current = Path(current_path)
            if not current.exists():
                return f"Error: Current screenshot not found at {current_path}"
        else:
            current = await MediaCapture.take_screenshot(name="compare_current")

        client = get_gemini_client()
        comparison = await client.compare_images(baseline, current, prompt)
        return comparison

    @mcp.tool()
    async def validate_ui_state(
        expected_description: str,
        screenshot_path: str | None = None,
    ) -> str:
        """Verify the UI matches an expected description.

        Takes a screenshot (if not provided) and asks Gemini to verify
        the UI state matches the expected description.

        Args:
            expected_description: Description of the expected UI state
            screenshot_path: Optional path to existing screenshot

        Returns:
            Validation result with pass/fail status and details
        """
        if screenshot_path:
            path = Path(screenshot_path)
            if not path.exists():
                return f"Error: Screenshot not found at {screenshot_path}"
        else:
            path = await MediaCapture.take_screenshot(name="validate")

        client = get_gemini_client()
        result = await client.validate_ui_state(path, expected_description)

        status = "PASSED" if result["passed"] else "FAILED"
        return f"""Validation {status}

Observation: {result['message']}

Details:
{result['details']}

Screenshot: {path}"""

    @mcp.tool()
    async def analyze_ui_elements(
        focus: str | None = None,
        screenshot_path: str | None = None,
    ) -> str:
        """Analyze UI elements in the current page.

        Provides a detailed analysis of visible UI elements including
        layout, interactive elements, text content, and styling.

        Args:
            focus: Optional specific aspect to focus on
            screenshot_path: Optional path to existing screenshot

        Returns:
            Detailed UI element analysis
        """
        if screenshot_path:
            path = Path(screenshot_path)
            if not path.exists():
                return f"Error: Screenshot not found at {screenshot_path}"
        else:
            path = await MediaCapture.take_screenshot(name="ui_elements")

        prompt = PromptTemplates.ui_analysis(focus)
        client = get_gemini_client()
        analysis = await client.analyze_image(path, prompt)
        return analysis

    @mcp.tool()
    async def check_for_errors(screenshot_path: str | None = None) -> str:
        """Check the UI for error states or issues.

        Analyzes the page for error messages, validation errors,
        broken elements, or other visual issues.

        Args:
            screenshot_path: Optional path to existing screenshot

        Returns:
            Error detection analysis
        """
        if screenshot_path:
            path = Path(screenshot_path)
            if not path.exists():
                return f"Error: Screenshot not found at {screenshot_path}"
        else:
            path = await MediaCapture.take_screenshot(name="error_check")

        prompt = PromptTemplates.error_detection()
        client = get_gemini_client()
        analysis = await client.analyze_image(path, prompt)
        return analysis

    @mcp.tool()
    async def analyze_form(screenshot_path: str | None = None) -> str:
        """Analyze a form in the current page.

        Identifies form fields, labels, validation states,
        and provides a structured summary.

        Args:
            screenshot_path: Optional path to existing screenshot

        Returns:
            Form analysis
        """
        if screenshot_path:
            path = Path(screenshot_path)
            if not path.exists():
                return f"Error: Screenshot not found at {screenshot_path}"
        else:
            path = await MediaCapture.take_screenshot(name="form_analysis")

        prompt = PromptTemplates.form_validation()
        client = get_gemini_client()
        analysis = await client.analyze_image(path, prompt)
        return analysis
