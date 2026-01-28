"""Browser lifecycle management singleton."""

from typing import Literal
import sys

from playwright.async_api import async_playwright, Browser, BrowserContext, Page, Playwright

from ..config import get_settings


class BrowserManager:
    """Singleton manager for browser lifecycle."""

    _instance: "BrowserManager | None" = None
    _playwright: Playwright | None = None
    _browser: Browser | None = None
    _context: BrowserContext | None = None
    _page: Page | None = None
    _is_recording: bool = False
    _video_path: str | None = None

    def __new__(cls) -> "BrowserManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @property
    def is_launched(self) -> bool:
        """Check if browser is currently launched."""
        return self._browser is not None and self._browser.is_connected()

    @property
    def page(self) -> Page | None:
        """Get the current page."""
        return self._page

    @property
    def is_recording(self) -> bool:
        """Check if video recording is active."""
        return self._is_recording

    async def launch(
        self,
        browser_type: Literal["chromium", "firefox", "webkit"] | None = None,
        headless: bool | None = None,
        viewport_width: int = 1280,
        viewport_height: int = 720,
        record_video: bool = False,
    ) -> Page:
        """Launch browser and return the page.

        Args:
            browser_type: Type of browser to launch
            headless: Whether to run headless
            viewport_width: Viewport width in pixels
            viewport_height: Viewport height in pixels
            record_video: Whether to record video

        Returns:
            The browser page instance
        """
        if self.is_launched:
            await self.close()

        settings = get_settings()
        browser_type = browser_type or settings.browser_type
        headless = headless if headless is not None else settings.browser_headless

        self._playwright = await async_playwright().start()

        # Get the browser launcher
        if browser_type == "chromium":
            launcher = self._playwright.chromium
        elif browser_type == "firefox":
            launcher = self._playwright.firefox
        elif browser_type == "webkit":
            launcher = self._playwright.webkit
        else:
            launcher = self._playwright.chromium

        self._browser = await launcher.launch(headless=headless)

        # Context options
        context_options = {
            "viewport": {"width": viewport_width, "height": viewport_height},
        }

        # Add video recording if requested
        if record_video:
            settings.ensure_directories()
            context_options["record_video_dir"] = str(settings.artifacts_dir)
            context_options["record_video_size"] = {
                "width": viewport_width,
                "height": viewport_height,
            }
            self._is_recording = True

        self._context = await self._browser.new_context(**context_options)
        self._page = await self._context.new_page()

        # Log to stderr (not stdout) for MCP compliance
        print(f"Browser launched: {browser_type}, headless={headless}", file=sys.stderr)

        return self._page

    async def close(self) -> str | None:
        """Close browser and return video path if recording.

        Returns:
            Path to recorded video if recording was active, None otherwise
        """
        video_path = None

        if self._page and self._is_recording:
            try:
                video = self._page.video
                if video:
                    video_path = await video.path()
                    self._video_path = video_path
            except Exception:
                pass

        if self._context:
            await self._context.close()
            self._context = None

        if self._browser:
            await self._browser.close()
            self._browser = None

        if self._playwright:
            await self._playwright.stop()
            self._playwright = None

        self._page = None
        self._is_recording = False

        print("Browser closed", file=sys.stderr)

        return video_path

    async def new_context(
        self,
        viewport_width: int = 1280,
        viewport_height: int = 720,
        record_video: bool = False,
    ) -> Page:
        """Create a new browser context (for test isolation).

        Args:
            viewport_width: Viewport width in pixels
            viewport_height: Viewport height in pixels
            record_video: Whether to record video

        Returns:
            A new page in the new context
        """
        if not self._browser:
            raise RuntimeError("Browser not launched. Call launch() first.")

        # Close existing context
        if self._context:
            if self._page and self._is_recording:
                try:
                    video = self._page.video
                    if video:
                        await video.path()
                except Exception:
                    pass
            await self._context.close()

        settings = get_settings()
        context_options = {
            "viewport": {"width": viewport_width, "height": viewport_height},
        }

        if record_video:
            settings.ensure_directories()
            context_options["record_video_dir"] = str(settings.artifacts_dir)
            context_options["record_video_size"] = {
                "width": viewport_width,
                "height": viewport_height,
            }
            self._is_recording = True
        else:
            self._is_recording = False

        self._context = await self._browser.new_context(**context_options)
        self._page = await self._context.new_page()

        return self._page


# Global instance getter
_manager: BrowserManager | None = None


def get_browser_manager() -> BrowserManager:
    """Get the global browser manager instance."""
    global _manager
    if _manager is None:
        _manager = BrowserManager()
    return _manager
