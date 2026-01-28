# Gemini UI Testing MCP Plugin

A Claude Code plugin for visual UI testing using Gemini vision and Playwright browser automation.

## Features

- **Browser Automation**: Full Playwright integration for browser control (click, type, navigate, etc.)
- **Gemini Vision Analysis**: Use Gemini to analyze screenshots and videos for visual testing
- **JSON Test Files**: Define reusable tests in simple JSON format
- **Visual Assertions**: Assert UI state using natural language descriptions
- **Screenshot Comparison**: Compare current UI against baseline screenshots
- **Video Recording**: Record browser sessions and analyze with Gemini for animation/UX issues

## Installation

### Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) package manager
- Gemini API key

### Setup

1. Clone this repository:
   ```bash
   git clone <repository-url>
   cd Gemini-UI-Testing-MCP
   ```

2. Install dependencies:
   ```bash
   uv sync
   ```

3. Install Playwright browsers:
   ```bash
   uv run playwright install chromium
   ```

4. Configure environment:
   ```bash
   cp .env.example .env
   # Edit .env and add your GEMINI_API_KEY
   ```

5. Use with Claude Code:
   ```bash
   claude --plugin-dir .
   ```

## Usage

### Running Tests

Use the `/ui-test` command to run a test file:

```
/ui-test tests/examples/login-test.json
```

### Example Tests

The repository includes several example tests in `tests/examples/`:

| Test File | Description |
|-----------|-------------|
| `login-test.json` | Tests a login flow with form filling and navigation |
| `dashboard-loading-alpha.json` | Tests a loading experience (smooth, successful load) |
| `dashboard-loading-beta.json` | Tests a loading experience (ends in error state) |
| `dashboard-loading-gamma.json` | Tests a loading experience (has subtle animation freeze) |

The dashboard loading tests demonstrate video analysis capabilities - they record the loading animation and use Gemini to detect issues like frozen spinners, error states, or UI glitches.

**Run an example:**
```
/ui-test tests/examples/dashboard-loading-alpha.json
```

### Test File Format

Tests are defined in JSON files:

```json
{
  "name": "My Test",
  "description": "What this test verifies",
  "baseUrl": "https://example.com",
  "browser": {
    "type": "chromium",
    "headless": true,
    "viewport": { "width": 1280, "height": 720 }
  },
  "steps": [
    { "action": "navigate", "url": "/" },
    { "action": "screenshot", "name": "homepage" },
    { "action": "assert_visual", "prompt": "Verify the homepage has a header and navigation" },
    { "action": "click", "selector": "a.login" },
    { "action": "type", "selector": "input[name='email']", "text": "user@example.com" }
  ]
}
```

### Supported Actions

| Action | Parameters | Description |
|--------|------------|-------------|
| `navigate` | `url` | Navigate to URL |
| `click` | `selector`, `timeout?` | Click element |
| `type` | `selector`, `text`, `delay?` | Type text |
| `press_key` | `key` | Press keyboard key |
| `hover` | `selector` | Hover over element |
| `scroll` | `selector?`, `x?`, `y?` | Scroll page |
| `wait` | `condition`, `selector?`, `timeout?` | Wait for condition |
| `delay` | `ms` | Wait milliseconds |
| `screenshot` | `name?`, `fullPage?`, `selector?` | Capture screenshot |
| `start_recording` | `name?` | Start video recording |
| `stop_recording` | - | Stop recording |
| `assert_visual` | `prompt` | Verify UI state with Gemini |
| `analyze` | `prompt` | Analyze screenshot with Gemini |
| `analyze_video` | `prompt` | Analyze recorded video with Gemini |
| `compare` | `baseline`, `prompt?` | Compare screenshots |

### Interactive Testing

You can also use the MCP tools directly for interactive testing:

1. Launch browser: `browser_launch`
2. Navigate: `navigate_to "https://example.com"`
3. Take screenshot: `take_screenshot`
4. Analyze with Gemini: `analyze_screenshot "Describe what you see"`
5. Close: `browser_close`

## MCP Tools

### Browser Control
- `browser_launch` - Launch browser
- `browser_close` - Close browser
- `navigate_to` - Navigate to URL
- `click_element` - Click element
- `type_text` - Type into input
- `press_key` - Press keyboard key
- `hover_element` - Hover over element
- `scroll_page` - Scroll page
- `wait_for_element` - Wait for element
- `wait_for_delay` - Wait milliseconds

### Media Capture
- `take_screenshot` - Capture screenshot
- `start_video_recording` - Start recording
- `stop_video_recording` - Stop recording

### Gemini Vision
- `analyze_screenshot` - Analyze screenshot
- `analyze_video` - Analyze video
- `compare_screenshots` - Compare two screenshots
- `validate_ui_state` - Verify UI matches description
- `analyze_ui_elements` - Detailed UI analysis
- `check_for_errors` - Detect error states
- `analyze_form` - Analyze form fields

### Test Runner
- `run_test_file` - Execute test file
- `list_test_files` - List available tests
- `validate_test_schema` - Validate test file
- `create_test_template` - Create test template

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | (required) | Your Gemini API key |
| `GEMINI_MODEL` | `gemini-2.0-flash` | Gemini model to use |
| `BROWSER_HEADLESS` | `true` | Run browser headlessly |
| `BROWSER_TYPE` | `chromium` | Browser type |
| `TESTS_DIR` | `./tests` | Test files directory |
| `ARTIFACTS_DIR` | `./artifacts` | Screenshots/videos directory |

## Development

### Running the MCP Server Directly

```bash
uv run gemini-ui-testing
```

### Project Structure

```
Gemini-UI-Testing-MCP/
├── .claude-plugin/plugin.json    # Plugin manifest
├── commands/ui-test.md           # /ui-test command
├── skills/ui-testing/SKILL.md    # UI testing skill
├── tests/examples/               # Example test files
│   ├── login.html                # Sample login page
│   ├── dashboard.html            # Sample dashboard page
│   ├── loading-alpha.html        # Loading page (success)
│   ├── loading-beta.html         # Loading page (error)
│   ├── loading-gamma.html        # Loading page (frozen spinner)
│   ├── login-test.json           # Login flow test
│   ├── dashboard-loading-alpha.json
│   ├── dashboard-loading-beta.json
│   └── dashboard-loading-gamma.json
└── src/gemini_ui_testing/
    ├── server.py                 # MCP server entry
    ├── config.py                 # Configuration
    ├── browser/                  # Browser automation
    ├── vision/                   # Gemini integration
    ├── runner/                   # Test execution
    └── tools/                    # MCP tool definitions
```

## License

MIT
