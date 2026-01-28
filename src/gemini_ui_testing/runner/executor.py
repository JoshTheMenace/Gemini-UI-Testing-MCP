"""Test executor for running test files step by step."""

import json
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

from ..browser.manager import get_browser_manager
from ..browser.actions import BrowserActions
from ..browser.media import MediaCapture
from ..vision.client import get_gemini_client
from ..config import get_settings
from .schema import TestFile, TestStep, StepResult, TestResult


class TestExecutor:
    """Executes test files step by step."""

    def __init__(self):
        self._screenshots: dict[str, Path] = {}
        self._last_video_path: Path | None = None

    async def execute_test(self, test: TestFile) -> TestResult:
        """Execute a complete test file.

        Args:
            test: Parsed test file

        Returns:
            TestResult with all step results
        """
        start_time = time.time()
        step_results: list[StepResult] = []
        manager = get_browser_manager()

        try:
            # Launch browser with test configuration
            await manager.launch(
                browser_type=test.browser.type,
                headless=test.browser.headless,
                viewport_width=test.browser.viewport.width,
                viewport_height=test.browser.viewport.height,
            )

            # Execute each step
            for idx, step in enumerate(test.steps):
                step_start = time.time()
                try:
                    result = await self._execute_step(step, test.baseUrl)
                    result.step_index = idx
                    result.duration_ms = int((time.time() - step_start) * 1000)
                    step_results.append(result)

                    # Log progress to stderr
                    status_icon = "✓" if result.status == "passed" else "✗"
                    print(
                        f"  {status_icon} Step {idx + 1}/{len(test.steps)}: {step.action} - {result.status}",
                        file=sys.stderr,
                    )

                    # Stop on failure or error
                    if result.status in ("failed", "error"):
                        # Mark remaining steps as skipped
                        for remaining_idx in range(idx + 1, len(test.steps)):
                            step_results.append(
                                StepResult(
                                    step_index=remaining_idx,
                                    action=test.steps[remaining_idx].action,
                                    status="skipped",
                                    message="Skipped due to previous failure",
                                )
                            )
                        break

                except Exception as e:
                    step_results.append(
                        StepResult(
                            step_index=idx,
                            action=step.action,
                            status="error",
                            message=str(e),
                            duration_ms=int((time.time() - step_start) * 1000),
                        )
                    )
                    # Mark remaining steps as skipped
                    for remaining_idx in range(idx + 1, len(test.steps)):
                        step_results.append(
                            StepResult(
                                step_index=remaining_idx,
                                action=test.steps[remaining_idx].action,
                                status="skipped",
                                message="Skipped due to previous error",
                            )
                        )
                    break

        finally:
            # Always close browser
            await manager.close()

        # Calculate summary
        duration_ms = int((time.time() - start_time) * 1000)
        passed = sum(1 for r in step_results if r.status == "passed")
        failed = sum(1 for r in step_results if r.status == "failed")
        errors = sum(1 for r in step_results if r.status == "error")

        overall_status: str
        if errors > 0:
            overall_status = "error"
        elif failed > 0:
            overall_status = "failed"
        else:
            overall_status = "passed"

        return TestResult(
            test_name=test.name,
            status=overall_status,
            total_steps=len(test.steps),
            passed_steps=passed,
            failed_steps=failed,
            error_steps=errors,
            step_results=step_results,
            duration_ms=duration_ms,
        )

    async def _execute_step(self, step: TestStep, base_url: str | None) -> StepResult:
        """Execute a single test step.

        Args:
            step: The step to execute
            base_url: Base URL for relative paths

        Returns:
            StepResult for this step
        """
        action = step.action

        if action == "navigate":
            return await self._step_navigate(step, base_url)
        elif action == "click":
            return await self._step_click(step)
        elif action == "type":
            return await self._step_type(step)
        elif action == "press_key":
            return await self._step_press_key(step)
        elif action == "hover":
            return await self._step_hover(step)
        elif action == "scroll":
            return await self._step_scroll(step)
        elif action == "wait":
            return await self._step_wait(step)
        elif action == "delay":
            return await self._step_delay(step)
        elif action == "screenshot":
            return await self._step_screenshot(step)
        elif action == "start_recording":
            return await self._step_start_recording(step)
        elif action == "stop_recording":
            return await self._step_stop_recording(step)
        elif action == "assert_visual":
            return await self._step_assert_visual(step)
        elif action == "analyze":
            return await self._step_analyze(step)
        elif action == "analyze_video":
            return await self._step_analyze_video(step)
        elif action == "compare":
            return await self._step_compare(step)
        else:
            return StepResult(
                step_index=0,
                action=action,
                status="error",
                message=f"Unknown action: {action}",
            )

    async def _step_navigate(self, step: TestStep, base_url: str | None) -> StepResult:
        """Execute navigate action."""
        url = step.url
        if base_url and url and not url.startswith(("http://", "https://", "file://")):
            url = urljoin(base_url, url)

        final_url = await BrowserActions.navigate(url, timeout=step.timeout or 30000)
        return StepResult(
            step_index=0,
            action="navigate",
            status="passed",
            message=f"Navigated to {final_url}",
        )

    async def _step_click(self, step: TestStep) -> StepResult:
        """Execute click action."""
        await BrowserActions.click(step.selector, timeout=step.timeout or 30000)
        return StepResult(
            step_index=0,
            action="click",
            status="passed",
            message=f"Clicked element: {step.selector}",
        )

    async def _step_type(self, step: TestStep) -> StepResult:
        """Execute type action."""
        await BrowserActions.type_text(
            step.selector,
            step.text,
            delay=step.delay or 0,
            timeout=step.timeout or 30000,
        )
        return StepResult(
            step_index=0,
            action="type",
            status="passed",
            message=f"Typed text into: {step.selector}",
        )

    async def _step_press_key(self, step: TestStep) -> StepResult:
        """Execute press_key action."""
        await BrowserActions.press_key(step.key)
        return StepResult(
            step_index=0,
            action="press_key",
            status="passed",
            message=f"Pressed key: {step.key}",
        )

    async def _step_hover(self, step: TestStep) -> StepResult:
        """Execute hover action."""
        await BrowserActions.hover(step.selector, timeout=step.timeout or 30000)
        return StepResult(
            step_index=0,
            action="hover",
            status="passed",
            message=f"Hovered over: {step.selector}",
        )

    async def _step_scroll(self, step: TestStep) -> StepResult:
        """Execute scroll action."""
        await BrowserActions.scroll(selector=step.selector, x=step.x, y=step.y)
        message = f"Scrolled to element: {step.selector}" if step.selector else f"Scrolled by ({step.x}, {step.y})"
        return StepResult(
            step_index=0,
            action="scroll",
            status="passed",
            message=message,
        )

    async def _step_wait(self, step: TestStep) -> StepResult:
        """Execute wait action."""
        timeout = step.timeout or 30000

        if step.condition == "element":
            success = await BrowserActions.wait_for_element(
                step.selector, state="visible", timeout=timeout
            )
            if success:
                return StepResult(
                    step_index=0,
                    action="wait",
                    status="passed",
                    message=f"Element appeared: {step.selector}",
                )
            else:
                return StepResult(
                    step_index=0,
                    action="wait",
                    status="failed",
                    message=f"Timeout waiting for element: {step.selector}",
                )

        elif step.condition == "hidden":
            success = await BrowserActions.wait_for_element(
                step.selector, state="hidden", timeout=timeout
            )
            if success:
                return StepResult(
                    step_index=0,
                    action="wait",
                    status="passed",
                    message=f"Element hidden: {step.selector}",
                )
            else:
                return StepResult(
                    step_index=0,
                    action="wait",
                    status="failed",
                    message=f"Timeout waiting for element to hide: {step.selector}",
                )

        elif step.condition == "navigation":
            await BrowserActions.wait_for_navigation(timeout=timeout)
            return StepResult(
                step_index=0,
                action="wait",
                status="passed",
                message="Navigation completed",
            )

        return StepResult(
            step_index=0,
            action="wait",
            status="error",
            message=f"Unknown wait condition: {step.condition}",
        )

    async def _step_delay(self, step: TestStep) -> StepResult:
        """Execute delay action."""
        await BrowserActions.delay(step.ms)
        return StepResult(
            step_index=0,
            action="delay",
            status="passed",
            message=f"Waited {step.ms}ms",
        )

    async def _step_screenshot(self, step: TestStep) -> StepResult:
        """Execute screenshot action."""
        path = await MediaCapture.take_screenshot(
            name=step.name,
            full_page=step.fullPage or False,
            selector=step.selector,
        )

        # Store screenshot for later reference
        if step.name:
            self._screenshots[step.name] = path

        return StepResult(
            step_index=0,
            action="screenshot",
            status="passed",
            message=f"Screenshot saved",
            screenshot_path=str(path),
        )

    async def _step_start_recording(self, step: TestStep) -> StepResult:
        """Execute start_recording action."""
        result = await MediaCapture.start_recording(name=step.name)
        return StepResult(
            step_index=0,
            action="start_recording",
            status="passed",
            message=result,
        )

    async def _step_stop_recording(self, step: TestStep) -> StepResult:
        """Execute stop_recording action."""
        path = await MediaCapture.stop_recording()

        # Store video path for later analysis
        if path:
            self._last_video_path = path

        return StepResult(
            step_index=0,
            action="stop_recording",
            status="passed",
            message=f"Video saved: {path}" if path else "Recording stopped",
        )

    async def _step_assert_visual(self, step: TestStep) -> StepResult:
        """Execute assert_visual action."""
        # Take a screenshot first
        screenshot_path = await MediaCapture.take_screenshot(name="assert_visual")

        # Validate with Gemini
        client = get_gemini_client()
        result = await client.validate_ui_state(screenshot_path, step.prompt)

        if result["passed"]:
            return StepResult(
                step_index=0,
                action="assert_visual",
                status="passed",
                message=result["message"],
                details=result,
                screenshot_path=str(screenshot_path),
            )
        else:
            return StepResult(
                step_index=0,
                action="assert_visual",
                status="failed",
                message=result["message"],
                details=result,
                screenshot_path=str(screenshot_path),
            )

    async def _step_analyze(self, step: TestStep) -> StepResult:
        """Execute analyze action."""
        # Take a screenshot first
        screenshot_path = await MediaCapture.take_screenshot(name="analyze")

        # Analyze with Gemini
        client = get_gemini_client()
        analysis = await client.analyze_image(screenshot_path, step.prompt)

        return StepResult(
            step_index=0,
            action="analyze",
            status="passed",
            message="Analysis complete",
            details={"analysis": analysis},
            screenshot_path=str(screenshot_path),
        )

    async def _step_analyze_video(self, step: TestStep) -> StepResult:
        """Execute analyze_video action."""
        if not self._last_video_path or not self._last_video_path.exists():
            return StepResult(
                step_index=0,
                action="analyze_video",
                status="error",
                message="No video available. Use stop_recording before analyze_video.",
            )

        # Analyze video with Gemini
        client = get_gemini_client()
        analysis = await client.analyze_video(self._last_video_path, step.prompt)

        return StepResult(
            step_index=0,
            action="analyze_video",
            status="passed",
            message="Video analysis complete",
            details={"analysis": analysis, "video_path": str(self._last_video_path)},
        )

    async def _step_compare(self, step: TestStep) -> StepResult:
        """Execute compare action."""
        # Get baseline path
        settings = get_settings()
        baseline_path = Path(step.baseline)
        if not baseline_path.is_absolute():
            baseline_path = settings.artifacts_dir / step.baseline

        if not baseline_path.exists():
            # Check if it's a named screenshot from this test
            if step.baseline in self._screenshots:
                baseline_path = self._screenshots[step.baseline]
            else:
                return StepResult(
                    step_index=0,
                    action="compare",
                    status="error",
                    message=f"Baseline not found: {step.baseline}",
                )

        # Take current screenshot
        current_path = await MediaCapture.take_screenshot(name="compare_current")

        # Compare with Gemini
        client = get_gemini_client()
        comparison = await client.compare_images(baseline_path, current_path, step.prompt)

        return StepResult(
            step_index=0,
            action="compare",
            status="passed",
            message="Comparison complete",
            details={"comparison": comparison, "baseline": str(baseline_path)},
            screenshot_path=str(current_path),
        )


async def load_and_execute_test(test_path: Path) -> TestResult:
    """Load a test file and execute it.

    Args:
        test_path: Path to the JSON test file

    Returns:
        TestResult with execution results
    """
    with open(test_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    test = TestFile.model_validate(data)
    executor = TestExecutor()
    return await executor.execute_test(test)


def validate_test_file(test_path: Path) -> tuple[bool, str, TestFile | None]:
    """Validate a test file without executing it.

    Args:
        test_path: Path to the JSON test file

    Returns:
        Tuple of (is_valid, message, parsed_test_or_none)
    """
    try:
        with open(test_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        test = TestFile.model_validate(data)
        return True, f"Valid test file with {len(test.steps)} steps", test

    except json.JSONDecodeError as e:
        return False, f"Invalid JSON: {e}", None
    except Exception as e:
        return False, f"Validation error: {e}", None
