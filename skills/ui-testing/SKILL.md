# UI Testing Skill

You have access to visual UI testing tools that combine Playwright browser automation with Gemini vision analysis.

## Available Tools

### Browser Control
- `browser_launch` - Start a browser (chromium/firefox/webkit, headless option)
- `browser_close` - Close the browser
- `navigate_to` - Go to a URL
- `click_element` - Click an element by CSS/XPath selector
- `type_text` - Type text into an input field
- `press_key` - Press keyboard keys (Enter, Tab, etc.)
- `hover_element` - Hover over an element
- `scroll_page` - Scroll the page or to an element
- `wait_for_element` - Wait for element to appear/disappear
- `wait_for_delay` - Wait specified milliseconds

### Screenshots & Recording
- `take_screenshot` - Capture page or element screenshot
- `start_video_recording` - Start recording browser session
- `stop_video_recording` - Stop recording and save video

### Gemini Vision Analysis
- `analyze_screenshot` - Ask Gemini about a screenshot
- `analyze_video` - Ask Gemini about a video recording
- `compare_screenshots` - Compare baseline vs current
- `validate_ui_state` - Verify UI matches expected description
- `analyze_ui_elements` - Get detailed UI element analysis
- `check_for_errors` - Check for error states in the UI
- `analyze_form` - Analyze form fields and validation

### Test Execution
- `run_test_file` - Execute a JSON test file
- `list_test_files` - List available tests
- `validate_test_schema` - Validate test file without running
- `create_test_template` - Create a new test file template

## Test File Format

Tests are JSON files with this structure:

```json
{
  "name": "Test Name",
  "description": "What this test verifies",
  "baseUrl": "https://example.com",
  "browser": {
    "type": "chromium",
    "headless": true,
    "viewport": { "width": 1280, "height": 720 }
  },
  "steps": [
    { "action": "navigate", "url": "/" },
    { "action": "click", "selector": "button.submit" },
    { "action": "assert_visual", "prompt": "Verify success message appears" }
  ]
}
```

## Supported Actions

| Action | Required Fields | Description |
|--------|----------------|-------------|
| `navigate` | `url` | Go to URL (relative to baseUrl or absolute) |
| `click` | `selector` | Click element |
| `type` | `selector`, `text` | Type into input |
| `press_key` | `key` | Press keyboard key |
| `hover` | `selector` | Hover over element |
| `scroll` | (optional: `selector`, `x`, `y`) | Scroll page |
| `wait` | `condition` | Wait for condition (element/hidden/navigation) |
| `delay` | `ms` | Wait fixed milliseconds |
| `screenshot` | (optional: `name`, `fullPage`, `selector`) | Capture screenshot |
| `start_recording` | (optional: `name`) | Start video |
| `stop_recording` | - | Stop video |
| `assert_visual` | `prompt` | Verify UI state with Gemini |
| `analyze` | `prompt` | Open-ended Gemini analysis |
| `compare` | `baseline` | Compare to baseline screenshot |

## Workflow Tips

1. **Interactive Testing**: Launch browser, navigate, interact with elements, and use Gemini to analyze what you see

2. **Creating Tests**: Use `create_test_template` to start, then modify the JSON to add your specific steps

3. **Debugging Failures**: When `assert_visual` fails, Gemini reports what it actually saw vs what was expected

4. **Visual Regression**: Use `compare_screenshots` to check for unexpected UI changes

5. **Always close browser**: Call `browser_close` when done to clean up resources
