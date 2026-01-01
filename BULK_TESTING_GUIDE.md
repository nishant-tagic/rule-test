# Bulk Testing Guide

This guide explains how to run bulk tests with multiple payloads and states.

## Overview

The bulk testing feature allows you to:
- Test multiple payloads in a single run
- Test different states for each payload
- Generate consolidated reports across all tests
- Compare results side-by-side

## Files

- **`bulk_test.py`** - Main bulk testing script
- **`test_payloads.json`** - Sample test file with multiple test cases

## Test File Format

Create a JSON file with the following structure:

```json
{
  "description": "Description of your test suite",
  "tests": [
    {
      "name": "Test 1 - Description",
      "state": "Maharashtra",
      "payload": {
        // Your complete API payload here
      }
    },
    {
      "name": "Test 2 - Description",
      "state": "Karnataka",
      "payload": {
        // Another API payload
      }
    }
  ]
}
```

### Test Case Fields

- **`name`** (required): Descriptive name for the test case
- **`state`** (optional): State filter for coverage matching. Use `null` or omit for no state filter
- **`payload`** (required): Complete API payload object

## Usage

### Method 1: Command Line

```bash
python bulk_test.py test_payloads.json
```

### Method 2: Interactive

```bash
python bulk_test.py
# Then enter the test file path when prompted
```

### Method 3: From Python

```python
from bulk_test import BulkTester

tester = BulkTester('test_payloads.json')
if tester.load_test_data():
    tester.run_tests()
```

## Output

The bulk test creates a folder: `api_results/bulk_test_YYYYMMDD_HHMMSS/`

### Generated Files

1. **`bulk_test_results.json`** - Raw results in JSON format
2. **`bulk_test_summary.xlsx`** - Excel summary with all test results
3. **`bulk_test_summary.md`** - Markdown summary report

### Individual Test Results

Each test case also generates its own session folder with:
- Token request/response
- API request/response
- Occupation mappings
- Coverage matching results
- Detailed markdown report
- Detailed Excel report

## Example Test File

See `test_payloads.json` for a complete example with 4 test cases:
1. Maharashtra state test
2. Karnataka state test
3. Delhi state test
4. No state filter test

## Customizing Tests

### Adding More Tests

Simply add more objects to the `tests` array:

```json
{
  "tests": [
    {
      "name": "Test 5 - Tamil Nadu",
      "state": "Tamil Nadu",
      "payload": { /* your payload */ }
    }
  ]
}
```

### Testing Different Scenarios

You can test various scenarios:
- Different states
- Different member combinations
- Different occupations
- Different tenures
- Different income levels
- Different employment types

### State Values

Common state values:
- `"Maharashtra"`
- `"Karnataka"`
- `"Delhi"`
- `"Tamil Nadu"`
- `"Gujarat"`
- `null` (for no state filter)

## Summary Report

The summary report includes:

### Excel Summary
- Test number and name
- State filter used
- Success/failure status
- API response status
- Response time
- Primary AGP classification
- Number of matching rules
- Highest rule score
- Member count
- Session folder path

### Markdown Summary
- Same information as Excel in markdown format
- Individual test session details
- Summary statistics (success rate, etc.)

### Console Output
- Real-time progress for each test
- Final summary statistics
- Paths to generated reports

## Tips

1. **Start Small**: Test with 2-3 payloads first to verify everything works
2. **Organize Tests**: Use descriptive names to identify tests easily
3. **State Testing**: Test both with and without state filters
4. **Review Individual Reports**: Each test generates detailed reports for deep analysis
5. **Compare Results**: Use the Excel summary to compare results across tests

## Troubleshooting

### Test File Not Found
- Verify the file path is correct
- Use absolute path if relative path doesn't work

### JSON Parse Error
- Validate your JSON using a JSON validator
- Check for missing commas, brackets, or quotes

### API Failures
- Check your network connection
- Verify API credentials are valid
- Check if the API endpoint is accessible

### Missing Dependencies
```bash
pip install -r requirements.txt
```

## Example Workflow

1. Create your test file:
```bash
cp test_payloads.json my_tests.json
# Edit my_tests.json with your test cases
```

2. Run the tests:
```bash
python bulk_test.py my_tests.json
```

3. Review results:
- Check console output for summary
- Open `bulk_test_summary.xlsx` for detailed comparison
- Review individual session folders for specific test details

4. Analyze:
- Compare matching rules across different states
- Identify patterns in coverage matching
- Verify API responses are consistent

## Advanced Usage

### Programmatic Access

```python
from bulk_test import BulkTester

# Initialize
tester = BulkTester('my_tests.json')

# Load and run
if tester.load_test_data():
    tester.run_tests()
    
    # Access results
    for result in tester.results:
        print(f"Test: {result['test_name']}")
        print(f"Success: {result['success']}")
        print(f"Matching Rules: {result['matching_rules']}")
```

### Custom Processing

You can extend the `BulkTester` class to add custom processing:

```python
class CustomBulkTester(BulkTester):
    def custom_analysis(self):
        # Your custom analysis code
        pass
```

## Support

For issues or questions:
1. Check the main README.md
2. Review individual test session logs
3. Verify test file format matches the template
