# TATA AIG API Workflow

Complete automated workflow for TATA AIG Personal Accident insurance quotation API with occupation mapping and coverage matching.

## 🔄 Workflow Steps

1. **Generate Token** - Automatically generates fresh access token
2. **Hit Main API** - Calls the quotation API with payload
3. **Map Occupations** - Maps occupations to AGP 2.0 classifications using Excel data
4. **Match Coverage** - Matches expected coverage rules based on member criteria
5. **Generate Reports** - Creates detailed Markdown and Excel reports
6. **Store Results** - Saves all requests and responses separately

## 📁 File Structure

```
├── complete_workflow.py     # Complete workflow with coverage matching
├── occupation_mapper.py     # Occupation mapping logic
├── coverage_matcher.py      # Coverage rule matching logic
├── occupation_lookup.py     # Interactive occupation lookup
├── bulk_test.py            # Bulk testing with multiple payloads
├── test_payloads.json      # Sample bulk test file
├── BULK_TESTING_GUIDE.md   # Bulk testing documentation
├── requirements.txt         # Dependencies
├── Occupation Master 1.xlsx # Occupation data (1,801 occupations)
├── ASGP_Coverage_Master_Day1_Sample_Draft_test_V4.xlsx # Coverage rules
└── api_results/            # Generated results folder
    ├── session_YYYYMMDD_HHMMSS/  # Individual test session
    │   ├── 01_token_request.json
    │   ├── 01_token_response.json
    │   ├── 02_api_request.json
    │   ├── 02_api_response.json
    │   ├── 03_occupation_mappings.json
    │   ├── 04_coverage_matching.json
    │   ├── 05_detailed_report.md
    │   └── 06_detailed_report.xlsx
    └── bulk_test_YYYYMMDD_HHMMSS/  # Bulk test results
        ├── bulk_test_results.json
        ├── bulk_test_summary.xlsx
        └── bulk_test_summary.md
```

## 🚀 Usage

### Run Complete Workflow
```bash
source venv/bin/activate
python complete_workflow.py
```

### Run with State Filter
```bash
source venv/bin/activate
python complete_workflow.py Gujarat
```

### Run Bulk Tests
```bash
source venv/bin/activate
python bulk_test.py test_payloads.json
```

See [BULK_TESTING_GUIDE.md](BULK_TESTING_GUIDE.md) for detailed bulk testing documentation.

### Interactive Occupation Lookup
```bash
source venv/bin/activate
python occupation_lookup.py
```

## 📊 Results Structure

Each workflow run creates a timestamped session folder with:

- **01_token_request.json** - Token generation request details
- **01_token_response.json** - Token response with access token
- **02_api_request.json** - Main API request payload and headers
- **02_api_response.json** - Complete API response data
- **03_occupation_mappings.json** - Occupation to AGP mapping results
- **04_coverage_matching.json** - Coverage rule matching results
- **05_detailed_report.md** - Comprehensive markdown report
- **06_detailed_report.xlsx** - Excel report with multiple sheets

## 📈 Excel Report Sheets

The Excel report includes 6 detailed sheets:

1. **Summary** - Overview of API status, metrics, and members
2. **API Response** - Quote details and response information
3. **Occupation Mappings** - Occupation to AGP classification mappings
4. **Expected Coverage** - Matched coverage rules based on criteria
5. **Coverage Comparison** - API response vs expected rules comparison
6. **Premium Breakup** - Detailed premium components, discounts, and loadings

## 🎯 Occupation Mapping

The system maps occupations to AGP 2.0 classifications:
- **A**: 233 occupations (lowest risk)
- **B**: 268 occupations
- **C**: 383 occupations  
- **D**: 908 occupations
- **E**: 4 occupations
- **F**: 5 occupations (highest risk)

### Mapping Features:
- **Exact matching** for perfect matches
- **Fuzzy matching** for similar occupation names
- **Keyword matching** for partial matches
- **Confidence scoring** for match quality
- **Alternative suggestions** for unmatched occupations

## 📋 Coverage Matching

The coverage matcher evaluates 240+ rules based on:
- **State** - Optional state filter
- **Channel** - Agency, Direct, Bancassurance
- **Member Type** - Self, Spouse, Children, Parents
- **AGP Classification** - Member-specific risk class
- **Age Range** - Member age eligibility
- **Income Range** - Annual income brackets
- **Tenure** - Policy duration
- **Employment Type** - Salaried, Self-employed, Homemaker, Student

### Rule Scoring:
- **State Match**: +100 points
- **Base Score**: 100 points
- **Highest Score Rules**: Prioritized in comparison

## 📋 Default Payload

The workflow uses this default payload if none provided:

```json
{
  "lob": "PA",
  "source": "TATA-AIG",
  "businessType": "New Business",
  "tenure": 5,
  "proposer": {
    "occupation": "Accountant",
    "annualIncome": 1000000
  },
  "memberDetails": [
    {
      "relationship": "Self",
      "occupation": "Agricultural Engineer",
      "employmentType": "Salaried"
    },
    {
      "relationship": "Spouse", 
      "occupation": "Air Traffic Controller",
      "employmentType": "Self employed"
    }
  ]
}
```

## 📈 Example Results

```
🏁 WORKFLOW COMPLETED
📁 Results: api_results/session_20260101_140922
📝 Markdown Report: api_results/session_20260101_140922/05_detailed_report.md
📊 Excel Report: api_results/session_20260101_140922/06_detailed_report.xlsx
```

## 🛠️ Dependencies

- requests>=2.31.0
- pandas>=2.3.0
- openpyxl>=3.1.0
- fuzzywuzzy>=0.18.0
- python-levenshtein>=0.27.0

## 📞 API Endpoints

- **Token**: `https://uatapigw-tataaig.auth.ap-south-1.amazoncognito.com/oauth2/token`
- **Quotation**: `https://bolt-api-dev.tataaig.com/quotation/pa/create`