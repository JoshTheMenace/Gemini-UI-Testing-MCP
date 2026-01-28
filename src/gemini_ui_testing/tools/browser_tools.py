"""Browser control MCP tools."""

from typing import Literal
from mcp.server.fastmcp import FastMCP

from ..browser.manager import get_browser_manager
from ..browser.actions import BrowserActions
from ..browser.media import MediaCapture


def register_browser_tools(mcp: FastMCP) -> None:
    """Register all browser-related MCP tools.

    Args:
        mcp: The FastMCP server instance
    """

    @mcp.tool()
    async def browser_launch(
        browser_type: Literal["chromium", "firefox", "webkit"] = "chromium",
        headless: bool = True,
        viewport_width: int = 1280,
        viewport_height: int = 720,
    ) -> str:
        """Launch a browser instance.

        Args:
            browser_type: Type of browser (chromium, firefox, webkit)
            headless: Run in headless mode
            viewport_width: Browser viewport width in pixels
            viewport_height: Browser viewport height in pixels

        Returns:
            Status message
        """
        manager = get_browser_manager()
        await manager.launch(
            browser_type=browser_type,
            headless=headless,
            viewport_width=viewport_width,
            viewport_height=viewport_height,
        )
        return f"Browser launched: {browser_type} (headless={headless}, viewport={viewport_width}x{viewport_height})"

    @mcp.tool()
    async def browser_close() -> str:
        """Close the browser instance.

        Returns:
            Status message
        """
        manager = get_browser_manager()
        video_path = await manager.close()
        if video_path:
            return f"Browser closed. Video saved: {video_path}"
        return "Browser closed"

    @mcp.tool()
    async def navigate_to(url: str, timeout: int = 30000) -> str:
        """Navigate to a URL.

        Args:
            url: The URL to navigate to
            timeout: Navigation timeout in milliseconds

        Returns:
            The final URL after navigation
        """
        final_url = await BrowserActions.navigate(url, timeout=timeout)
        return f"Navigated to: {final_url}"

    @mcp.tool()
    async def click_element(
        selector: str,
        timeout: int = 30000,
        force: bool = False,
    ) -> str:
        """Click an element on the page.

        Args:
            selector: CSS or XPath selector for the element
            timeout: Timeout waiting for element in milliseconds
            force: Force click even if element is obscured

        Returns:
            Status message
        """
        await BrowserActions.click(selector, timeout=timeout, force=force)
        return f"Clicked element: {selector}"

    @mcp.tool()
    async def type_text(
        selector: str,
        text: str,
        delay: int = 0,
        timeout: int = 30000,
    ) -> str:
        """Type text into an input field.

        Args:
            selector: CSS or XPath selector for the input
            text: Text to type
            delay: Delay between keystrokes in milliseconds
            timeout: Timeout waiting for element in milliseconds

        Returns:
            Status message
        """
        await BrowserActions.type_text(selector, text, delay=delay, timeout=timeout)
        return f"Typed text into: {selector}"

    @mcp.tool()
    async def press_key(key: str) -> str:
        """Press a keyboard key.

        Args:
            key: Key to press (e.g., 'Enter', 'Tab', 'Escape', 'ArrowDown')

        Returns:
            Status message
        """
        await BrowserActions.press_key(key)
        return f"Pressed key: {key}"

    @mcp.tool()
    async def hover_element(selector: str, timeout: int = 30000) -> str:
        """Hover over an element.

        Args:
            selector: CSS or XPath selector for the element
            timeout: Timeout waiting for element in milliseconds

        Returns:
            Status message
        """
        await BrowserActions.hover(selector, timeout=timeout)
        return f"Hovered over: {selector}"

    @mcp.tool()
    async def scroll_page(
        selector: str | None = None,
        x: int | None = None,
        y: int | None = None,
    ) -> str:
        """Scroll the page or to a specific element.

        Args:
            selector: Optional element selector to scroll into view
            x: Horizontal scroll amount in pixels
            y: Vertical scroll amount in pixels

        Returns:
            Status message
        """
        await BrowserActions.scroll(selector=selector, x=x, y=y)
        if selector:
            return f"Scrolled to element: {selector}"
        return f"Scrolled by: ({x or 0}, {y or 0})"

    @mcp.tool()
    async def wait_for_element(
        selector: str,
        state: Literal["visible", "hidden", "attached", "detached"] = "visible",
        timeout: int = 30000,
    ) -> str:
        """Wait for an element to reach a specific state.

        Args:
            selector: CSS or XPath selector for the element
            state: State to wait for (visible, hidden, attached, detached)
            timeout: Timeout in milliseconds

        Returns:
            Status message indicating success or timeout
        """
        success = await BrowserActions.wait_for_element(selector, state=state, timeout=timeout)
        if success:
            return f"Element reached state '{state}': {selector}"
        return f"Timeout waiting for element to be '{state}': {selector}"

    @mcp.tool()
    async def wait_for_delay(ms: int) -> str:
        """Wait for a specified number of milliseconds.

        Args:
            ms: Milliseconds to wait

        Returns:
            Status message
        """
        await BrowserActions.delay(ms)
        return f"Waited {ms}ms"

    @mcp.tool()
    async def take_screenshot(
        name: str | None = None,
        full_page: bool = False,
        selector: str | None = None,
    ) -> str:
        """Capture a screenshot of the page or element.

        Args:
            name: Optional name for the screenshot file
            full_page: Capture the entire scrollable page
            selector: Optional selector to screenshot a specific element

        Returns:
            Path to the saved screenshot
        """
        path = await MediaCapture.take_screenshot(
            name=name, full_page=full_page, selector=selector
        )
        return f"Screenshot saved: {path}"

    @mcp.tool()
    async def start_video_recording(name: str | None = None) -> str:
        """Start video recording of the browser session.

        Note: This creates a new browser context with video recording enabled.

        Args:
            name: Optional name for reference

        Returns:
            Status message
        """
        return await MediaCapture.start_recording(name=name)

    @mcp.tool()
    async def stop_video_recording() -> str:
        """Stop video recording and save the video.

        Returns:
            Path to the saved video or status message
        """
        path = await MediaCapture.stop_recording()
        if path:
            return f"Video saved: {path}"
        return "No recording was active"
