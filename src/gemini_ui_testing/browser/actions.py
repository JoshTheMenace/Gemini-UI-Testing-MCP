"""Browser action wrappers."""

import asyncio
from typing import Literal

from playwright.async_api import Page, TimeoutError as PlaywrightTimeout

from .manager import get_browser_manager


class BrowserActions:
    """Browser action methods."""

    @staticmethod
    def _get_page() -> Page:
        """Get the current page or raise error."""
        manager = get_browser_manager()
        if manager.page is None:
            raise RuntimeError("No browser page available. Launch browser first.")
        return manager.page

    @classmethod
    async def navigate(cls, url: str, timeout: int = 30000) -> str:
        """Navigate to a URL.

        Args:
            url: URL to navigate to
            timeout: Navigation timeout in milliseconds

        Returns:
            The final URL after navigation
        """
        page = cls._get_page()
        await page.goto(url, timeout=timeout, wait_until="domcontentloaded")
        return page.url

    @classmethod
    async def click(
        cls,
        selector: str,
        timeout: int = 30000,
        force: bool = False,
    ) -> None:
        """Click an element.

        Args:
            selector: CSS or XPath selector
            timeout: Timeout waiting for element
            force: Force click even if element is obscured
        """
        page = cls._get_page()
        await page.click(selector, timeout=timeout, force=force)

    @classmethod
    async def type_text(
        cls,
        selector: str,
        text: str,
        delay: int = 0,
        timeout: int = 30000,
    ) -> None:
        """Type text into an input field.

        Args:
            selector: CSS or XPath selector
            text: Text to type
            delay: Delay between keystrokes in milliseconds
            timeout: Timeout waiting for element
        """
        page = cls._get_page()
        await page.fill(selector, "", timeout=timeout)  # Clear first
        await page.type(selector, text, delay=delay)

    @classmethod
    async def press_key(cls, key: str) -> None:
        """Press a keyboard key.

        Args:
            key: Key to press (e.g., 'Enter', 'Tab', 'Escape')
        """
        page = cls._get_page()
        await page.keyboard.press(key)

    @classmethod
    async def hover(cls, selector: str, timeout: int = 30000) -> None:
        """Hover over an element.

        Args:
            selector: CSS or XPath selector
            timeout: Timeout waiting for element
        """
        page = cls._get_page()
        await page.hover(selector, timeout=timeout)

    @classmethod
    async def scroll(
        cls,
        selector: str | None = None,
        x: int | None = None,
        y: int | None = None,
    ) -> None:
        """Scroll the page or to an element.

        Args:
            selector: Element to scroll to (optional)
            x: Horizontal scroll amount (optional)
            y: Vertical scroll amount (optional)
        """
        page = cls._get_page()

        if selector:
            await page.locator(selector).scroll_into_view_if_needed()
        elif x is not None or y is not None:
            await page.evaluate(f"window.scrollBy({x or 0}, {y or 0})")
        else:
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")

    @classmethod
    async def wait_for_element(
        cls,
        selector: str,
        state: Literal["attached", "detached", "visible", "hidden"] = "visible",
        timeout: int = 30000,
    ) -> bool:
        """Wait for an element to reach a state.

        Args:
            selector: CSS or XPath selector
            state: State to wait for
            timeout: Timeout in milliseconds

        Returns:
            True if element reached state, False if timed out
        """
        page = cls._get_page()
        try:
            await page.wait_for_selector(selector, state=state, timeout=timeout)
            return True
        except PlaywrightTimeout:
            return False

    @classmethod
    async def wait_for_navigation(cls, timeout: int = 30000) -> str:
        """Wait for navigation to complete.

        Args:
            timeout: Timeout in milliseconds

        Returns:
            The URL after navigation
        """
        page = cls._get_page()
        await page.wait_for_load_state("domcontentloaded", timeout=timeout)
        return page.url

    @classmethod
    async def delay(cls, ms: int) -> None:
        """Wait for a fixed amount of time.

        Args:
            ms: Milliseconds to wait
        """
        await asyncio.sleep(ms / 1000)

    @classmethod
    async def get_element_text(cls, selector: str, timeout: int = 30000) -> str:
        """Get the text content of an element.

        Args:
            selector: CSS or XPath selector
            timeout: Timeout waiting for element

        Returns:
            The element's text content
        """
        page = cls._get_page()
        element = await page.wait_for_selector(selector, timeout=timeout)
        if element:
            return await element.text_content() or ""
        return ""

    @classmethod
    async def get_page_title(cls) -> str:
        """Get the current page title.

        Returns:
            The page title
        """
        page = cls._get_page()
        return await page.title()

    @classmethod
    async def get_current_url(cls) -> str:
        """Get the current page URL.

        Returns:
            The current URL
        """
        page = cls._get_page()
        return page.url

    @classmethod
    async def element_exists(cls, selector: str) -> bool:
        """Check if an element exists on the page.

        Args:
            selector: CSS or XPath selector

        Returns:
            True if element exists
        """
        page = cls._get_page()
        element = await page.query_selector(selector)
        return element is not None
