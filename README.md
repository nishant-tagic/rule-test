# TATA AIG API Workflow

Complete automated workflow for TATA AIG Personal Accident insurance quotation API with occupation mapping.

## 🔄 Workflow Steps

1. **Generate Token** - Automatically generates fresh access token
2. **Hit Main API** - Calls the quotation API with payload
3. **Map Occupations** - Maps occupations to AGP 2.0 classifications using Excel data
4. **Store Results** - Saves all requests and responses separately

## 📁 File Structure

```
├── api_workflow.py          # Main workflow script
├── occupation_mapper.py     # Occupation mapping logic
├── occupation_lookup.py     # Interactive occupation lookup
├── run_custom_workflow.py   # Custom payload runner
├── requirements.txt         # Dependencies
├── Occupation Master 1.xlsx # Occupation data (1,801 occupations)
└── api_results/            # Generated results folder
    └── session_YYYYMMDD_HHMMSS/
        ├── 01_token_request.json
        ├── 01_token_response.json
        ├── 02_api_request.json
        ├── 02_api_response.json
        ├── 03_occupation_mappings.json
        └── 04_workflow_summary.json
```

## 🚀 Usage

### Run Default Workflow
```bash
source venv/bin/activate
python api_workflow.py
```

### Run with Custom Payload
```bash
source venv/bin/activate
python run_custom_workflow.py
```

### Run from JSON File
```bash
source venv/bin/activate
python run_custom_workflow.py payload.json
```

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
- **04_workflow_summary.json** - Summary of entire workflow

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
      "occupation": "Agricultural Engineer"
    },
    {
      "relationship": "Spouse", 
      "occupation": "Air Traffic Controller"
    }
  ]
}
```

## 🔧 Customization

Modify `run_custom_workflow.py` to change:
- Policy details (tenure, dates, location)
- Member information (occupations, income, relationships)
- Proposer details

## 📈 Example Results

```
🏁 WORKFLOW COMPLETED
📁 Results stored in: api_results/session_20251231_145350
🔑 Token: ✅ Success
🚀 API: ✅ Success  
🎯 Occupations: 3 mapped (A:2, B:1)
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