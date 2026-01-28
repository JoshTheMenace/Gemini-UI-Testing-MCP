"""Screenshot and video capture functionality."""

from datetime import datetime
from pathlib import Path
import sys

from playwright.async_api import Page

from ..config import get_settings
from .manager import get_browser_manager


class MediaCapture:
    """Screenshot and video capture methods."""

    @staticmethod
    def _get_page() -> Page:
        """Get the current page or raise error."""
        manager = get_browser_manager()
        if manager.page is None:
            raise RuntimeError("No browser page available. Launch browser first.")
        return manager.page

    @staticmethod
    def _generate_filename(name: str | None, extension: str) -> str:
        """Generate a unique filename.

        Args:
            name: Optional base name
            extension: File extension (without dot)

        Returns:
            Generated filename
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        if name:
            # Sanitize the name
            safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
            return f"{safe_name}_{timestamp}.{extension}"
        return f"capture_{timestamp}.{extension}"

    @classmethod
    async def take_screenshot(
        cls,
        name: str | None = None,
        full_page: bool = False,
        selector: str | None = None,
    ) -> Path:
        """Capture a screenshot.

        Args:
            name: Optional name for the screenshot
            full_page: Whether to capture the full page
            selector: Optional selector to screenshot specific element

        Returns:
            Path to the saved screenshot
        """
        page = cls._get_page()
        settings = get_settings()
        settings.ensure_directories()

        filename = cls._generate_filename(name, "png")
        filepath = settings.artifacts_dir / filename

        if selector:
            element = await page.query_selector(selector)
            if element:
                await element.screenshot(path=str(filepath))
            else:
                raise ValueError(f"Element not found: {selector}")
        else:
            await page.screenshot(path=str(filepath), full_page=full_page)

        print(f"Screenshot saved: {filepath}", file=sys.stderr)
        return filepath

    @classmethod
    async def start_recording(cls, name: str | None = None) -> str:
        """Start video recording.

        Note: This requires launching a new context with video recording enabled.
        The video will be saved when the context is closed.

        Args:
            name: Optional name for the video (not used directly, for reference)

        Returns:
            Status message indicating recording has started
        """
        manager = get_browser_manager()

        if not manager.is_launched:
            raise RuntimeError("Browser not launched. Launch browser first.")

        if manager.is_recording:
            return "Recording is already in progress"

        # Get current URL to restore after context reset
        current_url = None
        if manager.page:
            current_url = manager.page.url

        # Create new context with video recording
        page = await manager.new_context(record_video=True)

        # Navigate back to the previous URL if there was one
        if current_url and current_url != "about:blank":
            await page.goto(current_url)

        print(f"Video recording started (name: {name})", file=sys.stderr)
        return "Video recording started. Call stop_recording to save the video."

    @classmethod
    async def stop_recording(cls) -> Path | None:
        """Stop video recording and save the video.

        Returns:
            Path to the saved video, or None if not recording
        """
        manager = get_browser_manager()

        if not manager.is_recording:
            return None

        # Get video path and current URL before closing context
        page = manager.page
        video_path = None
        current_url = None

        if page:
            current_url = page.url

        if page and page.video:
            # Get the video path
            try:
                video_path_str = await page.video.path()
                video_path = Path(video_path_str)
                print(f"Video saved: {video_path}", file=sys.stderr)
            except Exception as e:
                print(f"Error getting video path: {e}", file=sys.stderr)

        # Create new context without recording
        new_page = await manager.new_context(record_video=False)

        # Restore the page to the previous URL
        if current_url and current_url != "about:blank":
            await new_page.goto(current_url, wait_until="domcontentloaded")

        return video_path

    @classmethod
    async def get_page_content(cls) -> str:
        """Get the current page HTML content.

        Returns:
            The page HTML
        """
        page = cls._get_page()
        return await page.content()
