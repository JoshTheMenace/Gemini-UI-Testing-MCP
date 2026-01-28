"""Pydantic models for test file schema."""

from typing import Literal, Any
from pydantic import BaseModel, Field


class ViewportConfig(BaseModel):
    """Viewport configuration."""

    width: int = Field(default=1280, ge=320, le=3840)
    height: int = Field(default=720, ge=240, le=2160)


class BrowserConfig(BaseModel):
    """Browser configuration for a test."""

    type: Literal["chromium", "firefox", "webkit"] = Field(default="chromium")
    headless: bool = Field(default=True)
    viewport: ViewportConfig = Field(default_factory=ViewportConfig)


class TestStep(BaseModel):
    """A single test step."""

    action: Literal[
        "navigate",
        "click",
        "type",
        "press_key",
        "hover",
        "scroll",
        "wait",
        "delay",
        "screenshot",
        "start_recording",
        "stop_recording",
        "assert_visual",
        "analyze",
        "analyze_video",
        "compare",
    ] = Field(description="The action to perform")

    # Navigation
    url: str | None = Field(default=None, description="URL for navigate action")

    # Element interactions
    selector: str | None = Field(default=None, description="CSS/XPath selector")
    text: str | None = Field(default=None, description="Text for type action")
    key: str | None = Field(default=None, description="Key for press_key action")

    # Timing
    timeout: int | None = Field(default=None, description="Timeout in milliseconds")
    delay: int | None = Field(default=None, description="Delay between keystrokes")
    ms: int | None = Field(default=None, description="Milliseconds for delay action")

    # Wait conditions
    condition: Literal["element", "navigation", "hidden"] | None = Field(
        default=None, description="Wait condition type"
    )

    # Scroll
    x: int | None = Field(default=None, description="Horizontal scroll amount")
    y: int | None = Field(default=None, description="Vertical scroll amount")

    # Screenshots
    name: str | None = Field(default=None, description="Name for screenshot/recording")
    fullPage: bool | None = Field(default=None, description="Capture full page")

    # Vision analysis
    prompt: str | None = Field(default=None, description="Prompt for Gemini analysis")
    baseline: str | None = Field(default=None, description="Baseline image for comparison")

    def model_post_init(self, __context: Any) -> None:
        """Validate step has required fields for its action."""
        action = self.action

        if action == "navigate" and not self.url:
            raise ValueError("'navigate' action requires 'url' field")

        if action in ("click", "type", "hover") and not self.selector:
            raise ValueError(f"'{action}' action requires 'selector' field")

        if action == "type" and self.text is None:
            raise ValueError("'type' action requires 'text' field")

        if action == "press_key" and not self.key:
            raise ValueError("'press_key' action requires 'key' field")

        if action == "wait" and not self.condition:
            raise ValueError("'wait' action requires 'condition' field")

        if action == "wait" and self.condition == "element" and not self.selector:
            raise ValueError("'wait' with 'element' condition requires 'selector' field")

        if action == "delay" and self.ms is None:
            raise ValueError("'delay' action requires 'ms' field")

        if action == "assert_visual" and not self.prompt:
            raise ValueError("'assert_visual' action requires 'prompt' field")

        if action == "analyze" and not self.prompt:
            raise ValueError("'analyze' action requires 'prompt' field")

        if action == "analyze_video" and not self.prompt:
            raise ValueError("'analyze_video' action requires 'prompt' field")

        if action == "compare" and not self.baseline:
            raise ValueError("'compare' action requires 'baseline' field")


class TestFile(BaseModel):
    """Complete test file schema."""

    name: str = Field(description="Test name")
    description: str | None = Field(default=None, description="Test description")
    baseUrl: str | None = Field(default=None, description="Base URL for relative paths")
    browser: BrowserConfig = Field(default_factory=BrowserConfig)
    steps: list[TestStep] = Field(description="Test steps to execute")

    def model_post_init(self, __context: Any) -> None:
        """Validate test file."""
        if not self.steps:
            raise ValueError("Test must have at least one step")


class StepResult(BaseModel):
    """Result of a single step execution."""

    step_index: int
    action: str
    status: Literal["passed", "failed", "error", "skipped"]
    message: str | None = None
    details: dict | None = None
    screenshot_path: str | None = None
    duration_ms: int | None = None


class TestResult(BaseModel):
    """Complete test execution result."""

    test_name: str
    status: Literal["passed", "failed", "error"]
    total_steps: int
    passed_steps: int
    failed_steps: int
    error_steps: int
    step_results: list[StepResult]
    duration_ms: int
    error_message: str | None = None
