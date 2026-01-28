"""Prompt templates for Gemini vision analysis."""


class PromptTemplates:
    """Collection of prompt templates for various analysis tasks."""

    @staticmethod
    def ui_analysis(custom_prompt: str | None = None) -> str:
        """Generate a UI analysis prompt.

        Args:
            custom_prompt: Optional custom prompt to append

        Returns:
            The complete analysis prompt
        """
        base = """Analyze this UI screenshot and provide a detailed description including:
1. Overall layout and structure
2. Key UI elements visible (buttons, forms, navigation, etc.)
3. Text content visible
4. Color scheme and visual styling
5. Any potential usability issues"""

        if custom_prompt:
            return f"{base}\n\nAdditional focus: {custom_prompt}"
        return base

    @staticmethod
    def element_verification(element_description: str) -> str:
        """Generate a prompt to verify a specific element exists.

        Args:
            element_description: Description of the element to verify

        Returns:
            The verification prompt
        """
        return f"""Look at this UI screenshot and determine if the following element is present:

ELEMENT TO FIND: {element_description}

Respond with:
FOUND: YES or NO
LOCATION: Describe where on the screen (if found)
CONFIDENCE: HIGH, MEDIUM, or LOW
DETAILS: Any additional relevant observations"""

    @staticmethod
    def form_validation() -> str:
        """Generate a prompt for form validation analysis.

        Returns:
            The form validation prompt
        """
        return """Analyze this form UI and identify:
1. All form fields present (input types, labels, placeholders)
2. Required field indicators
3. Any validation messages or errors visible
4. Submit/action buttons
5. Form layout and accessibility considerations

Provide a structured summary of the form elements found."""

    @staticmethod
    def error_detection() -> str:
        """Generate a prompt to detect errors in the UI.

        Returns:
            The error detection prompt
        """
        return """Examine this UI screenshot for any error states:
1. Error messages or alerts
2. Failed validation indicators
3. Broken images or missing content
4. Layout issues or overlapping elements
5. Loading states or spinners that might indicate problems

Report any issues found with their location and severity."""

    @staticmethod
    def accessibility_check() -> str:
        """Generate a prompt for basic accessibility analysis.

        Returns:
            The accessibility check prompt
        """
        return """Analyze this UI for potential accessibility concerns:
1. Text contrast and readability
2. Button and link sizes (touch targets)
3. Presence of clear labels and instructions
4. Logical reading order
5. Color-only information indicators

Note: This is a visual analysis only and cannot detect programmatic accessibility features."""

    @staticmethod
    def comparison(focus: str | None = None) -> str:
        """Generate a prompt for comparing two screenshots.

        Args:
            focus: Optional specific aspect to focus comparison on

        Returns:
            The comparison prompt
        """
        base = """Compare these two UI screenshots (first is baseline, second is current):

Identify and report:
1. Elements that have been added
2. Elements that have been removed
3. Elements that have changed (position, size, color, text)
4. Layout or structural changes
5. Overall visual consistency

Conclude with whether the changes are significant or minor."""

        if focus:
            return f"{base}\n\nPay special attention to: {focus}"
        return base

    @staticmethod
    def video_flow_analysis(expected_flow: str | None = None) -> str:
        """Generate a prompt for analyzing a video of user interactions.

        Args:
            expected_flow: Optional description of expected user flow

        Returns:
            The video analysis prompt
        """
        base = """Analyze this video recording of a UI interaction carefully.

Watch the entire video and describe what happens, paying close attention to anything that seems inconsistent, unexpected, or unprofessional. Look for anything that doesn't flow smoothly or might indicate a bug or quality issue.

## Example Issues (not exhaustive)
These are just examples of the kinds of things that might be problems:
- A loading spinner that freezes mid-animation before content loads
- A page showing an error code briefly before recovering
- Content that takes unusually long to appear
- Elements that flicker or jump around

## Your Analysis

1. Describe the timeline of what you observe from start to finish
2. Note anything that seemed off, inconsistent, or didn't flow well
3. Call out any potential bugs or quality issues, even subtle ones
4. State whether the overall experience appeared smooth and polished"""

        if expected_flow:
            return f"""{base}

## Expected Behavior
{expected_flow}

Compare what actually happened to this expected behavior and note any differences."""
        return base

    @staticmethod
    def custom_assertion(assertion: str) -> str:
        """Generate a prompt for a custom assertion.

        Args:
            assertion: The assertion to verify

        Returns:
            The assertion prompt
        """
        return f"""Evaluate this UI screenshot against the following assertion:

ASSERTION: {assertion}

Determine if the assertion is TRUE or FALSE based on what you see.

Respond with:
RESULT: TRUE or FALSE
EVIDENCE: What you observe that supports your conclusion
CONFIDENCE: HIGH, MEDIUM, or LOW"""
