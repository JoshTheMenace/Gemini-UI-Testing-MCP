"""Browser automation module."""

from .manager import BrowserManager, get_browser_manager
from .actions import BrowserActions
from .media import MediaCapture

__all__ = ["BrowserManager", "get_browser_manager", "BrowserActions", "MediaCapture"]
