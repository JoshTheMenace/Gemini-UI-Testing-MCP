---
description: Run a visual UI test from a JSON test file
---

Run the UI test defined in the file: $ARGUMENTS

Follow these steps:

1. First, use `validate_test_schema` to check the test file is valid and understand what it will do
2. If validation passes, use `run_test_file` to execute the test
3. Report the results including:
   - Overall pass/fail status
   - Number of steps passed vs total
   - For any failed assertions, describe what Gemini observed vs what was expected
   - Include paths to any screenshots taken
4. If the test fails, provide actionable suggestions for what might be wrong

If no file path is provided, use `list_test_files` to show available tests.
