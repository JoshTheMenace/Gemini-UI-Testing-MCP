"""Gemini API client for vision analysis."""

import base64
import sys
from pathlib import Path

from google import genai
from google.genai import types

from ..config import get_settings


class GeminiClient:
    """Client for Gemini vision API."""

    _instance: "GeminiClient | None" = None
    _client: genai.Client | None = None

    def __new__(cls) -> "GeminiClient":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _get_client(self) -> genai.Client:
        """Get or create the Gemini client."""
        if self._client is None:
            settings = get_settings()
            if not settings.gemini_api_key:
                raise ValueError("GEMINI_API_KEY not configured")
            self._client = genai.Client(api_key=settings.gemini_api_key)
        return self._client

    async def analyze_image(self, image_path: Path, prompt: str) -> str:
        """Analyze an image with Gemini.

        Args:
            image_path: Path to the image file
            prompt: Analysis prompt

        Returns:
            Gemini's analysis response
        """
        settings = get_settings()
        client = self._get_client()

        # Read and encode the image
        with open(image_path, "rb") as f:
            image_data = f.read()

        # Determine MIME type
        suffix = image_path.suffix.lower()
        mime_type = {
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".gif": "image/gif",
            ".webp": "image/webp",
        }.get(suffix, "image/png")

        # Create the content with image
        response = await client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=[
                types.Content(
                    parts=[
                        types.Part.from_bytes(data=image_data, mime_type=mime_type),
                        types.Part.from_text(text=prompt),
                    ]
                )
            ],
        )

        result = response.text or "No response from Gemini"
        print(f"Gemini analysis complete for: {image_path.name}", file=sys.stderr)
        return result

    async def analyze_video(self, video_path: Path, prompt: str) -> str:
        """Analyze a video with Gemini.

        Args:
            video_path: Path to the video file
            prompt: Analysis prompt

        Returns:
            Gemini's analysis response
        """
        settings = get_settings()
        client = self._get_client()

        # Read video data
        with open(video_path, "rb") as f:
            video_data = f.read()

        # Determine MIME type
        suffix = video_path.suffix.lower()
        mime_type = {
            ".webm": "video/webm",
            ".mp4": "video/mp4",
            ".avi": "video/avi",
            ".mov": "video/quicktime",
        }.get(suffix, "video/webm")

        # Create the content with video
        response = await client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=[
                types.Content(
                    parts=[
                        types.Part.from_bytes(data=video_data, mime_type=mime_type),
                        types.Part.from_text(text=prompt),
                    ]
                )
            ],
        )

        result = response.text or "No response from Gemini"
        print(f"Gemini video analysis complete for: {video_path.name}", file=sys.stderr)
        return result

    async def compare_images(
        self,
        image1_path: Path,
        image2_path: Path,
        prompt: str | None = None,
    ) -> str:
        """Compare two images with Gemini.

        Args:
            image1_path: Path to the first image (baseline)
            image2_path: Path to the second image (current)
            prompt: Optional custom comparison prompt

        Returns:
            Gemini's comparison analysis
        """
        settings = get_settings()
        client = self._get_client()

        if prompt is None:
            prompt = (
                "Compare these two UI screenshots. The first image is the baseline, "
                "and the second is the current state. Identify any visual differences, "
                "including layout changes, missing elements, color changes, or text differences. "
                "Report whether the UIs are visually equivalent or describe the differences found."
            )

        # Read both images
        parts = []
        for img_path in [image1_path, image2_path]:
            with open(img_path, "rb") as f:
                image_data = f.read()
            suffix = img_path.suffix.lower()
            mime_type = {
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
            }.get(suffix, "image/png")
            parts.append(types.Part.from_bytes(data=image_data, mime_type=mime_type))

        parts.append(types.Part.from_text(text=prompt))

        response = await client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=[types.Content(parts=parts)],
        )

        result = response.text or "No response from Gemini"
        print(f"Gemini comparison complete: {image1_path.name} vs {image2_path.name}", file=sys.stderr)
        return result

    async def validate_ui_state(self, image_path: Path, expected_description: str) -> dict:
        """Validate that the UI matches an expected description.

        Args:
            image_path: Path to the screenshot
            expected_description: Description of expected UI state

        Returns:
            Dict with 'passed' (bool), 'message' (str), and 'details' (str)
        """
        prompt = f"""Analyze this UI screenshot and determine if it matches the following expected state:

EXPECTED: {expected_description}

Evaluate whether the screenshot matches the expected description. Be thorough but reasonable -
minor variations in exact wording or styling are acceptable if the core functionality and
content are present.

Respond in this exact format:
RESULT: PASS or FAIL
CONFIDENCE: HIGH, MEDIUM, or LOW
OBSERVATION: What you actually see in the screenshot
REASONING: Why it passes or fails the expected state"""

        response = await self.analyze_image(image_path, prompt)

        # Parse the response
        lines = response.strip().split("\n")
        result = {"passed": False, "message": "", "details": response}

        for line in lines:
            line = line.strip()
            if line.startswith("RESULT:"):
                result_value = line.replace("RESULT:", "").strip().upper()
                result["passed"] = result_value == "PASS"
            elif line.startswith("OBSERVATION:"):
                result["message"] = line.replace("OBSERVATION:", "").strip()

        if not result["message"]:
            result["message"] = "See details for full analysis"

        return result


# Global instance getter
_client: GeminiClient | None = None


def get_gemini_client() -> GeminiClient:
    """Get the global Gemini client instance."""
    global _client
    if _client is None:
        _client = GeminiClient()
    return _client
