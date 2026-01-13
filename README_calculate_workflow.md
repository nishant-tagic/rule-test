# Personal Accident Insurance Calculator

## Overview

The `calculate_workflow` function is a comprehensive Python function for calculating Personal Accident insurance premiums based on the TATA AIG "Accident Super Guard Plus" product specifications from the Excel file `V2_Calculation Illustration Accident Super Guard Plus version.xlsx`.

## Features

- **Multi-member calculations** - Supports Self, Spouse, and Dependent Children
- **Comprehensive coverage options** - 30+ coverage types including AD, PTD, PPD, TTD, and optional riders
- **Risk-based pricing** - AGP (A/B/C/D) risk classifications with appropriate loadings
- **Occupation-based loadings** - Different rates for Salaried, Self-employed, Professional, etc.
- **Tenure discounts** - Progressive discounts for longer policy terms (1-5 years)
- **Family discounts** - Additional savings for multiple family members
- **GST calculation** - Automatic 18% GST application
- **Detailed breakdowns** - Complete premium calculation transparency

## Quick Start

### Basic Usage

```python
from calculate_workflow import calculate_workflow

# Define family members
members = [
    {
        'dob': '15/03/1985',
        'relationship': 'Self',
        'gender': 'Male',
        'occupation': 'Software Engineer',
        'employmentType': 'Salaried',
        'annualIncome': 1200000,
        'riskClass': 'B'
    },
    {
        'dob': '22/08/1988',
        'relationship': 'Spouse',
        'gender': 'Female',
        'occupation': 'Teacher',
        'employmentType': 'Salaried',
        'annualIncome': 800000,
        'riskClass': 'A'
    }
]

# Calculate premium
result = calculate_workflow(
    members=members,
    tenure_years=2,
    base_ad_si=2500000,  # 25 lakhs
    family_discount_percent=5
)

print(f"Final Premium: ₹{result['policy_summary']['final_premium']:,.2f}")
```

### With Optional Coverages

```python
# Define optional coverages
optional_coverages = {
    'Child Education Benefit': {'selected': True, 'sum_insured': 500000},
    'Loan Shield': {'selected': True, 'sum_insured': 5000000},
    'Burns': {'selected': True, 'sum_insured': 750000},
    'Fractures': {'selected': True, 'sum_insured': 250000},
    'In-patient accidental hospitalization expenses': {'selected': True, 'sum_insured': 700000}
}

result = calculate_workflow(
    members=members,
    tenure_years=3,
    base_ad_si=5000000,  # 50 lakhs
    optional_coverages=optional_coverages,
    family_discount_percent=5,
    online_discount_percent=2,
    loan_amount=5000000
)
```

## Function Parameters

### Required Parameters

- **members** (List[Dict]): List of family members with details
  - `dob`: Date of birth (DD/MM/YYYY or YYYY-MM-DD)
  - `relationship`: 'Self', 'Spouse', 'Son', 'Daughter', etc.
  - `gender`: 'Male' or 'Female'
  - `occupation`: Occupation string
  - `employmentType`: 'Salaried', 'Self employed', 'Professional', 'Business', etc.
  - `annualIncome`: Annual income in rupees
  - `riskClass`: 'A', 'B', 'C', 'D' (optional)

### Optional Parameters

- **tenure_years** (int): Policy tenure (1-5 years, default: 2)
- **base_ad_si** (float): Base Accidental Death Sum Insured (default: 2,500,000)
- **base_ptd_si** (float): Base PTD SI (defaults to AD SI)
- **base_ppd_si** (float): Base PPD SI (defaults to PTD SI)
- **optional_coverages** (Dict): Optional coverage selections
- **family_discount_percent** (float): Family discount percentage
- **employee_discount_percent** (float): Employee discount percentage
- **online_discount_percent** (float): Online discount percentage
- **loan_amount** (float): Outstanding loan amount for Loan Shield

## Available Coverage Types

### Core Coverages (Mandatory)
- Accidental Death (AD)
- Permanent Total Disability (PTD)
- Permanent Partial Disability (PPD)
- Temporary Total Disability (TTD) - Income linked

### Optional Coverages
- Child Education Benefit
- Loan Shield
- Burns
- Fractures
- In-patient Accidental Hospitalization
- Out-patient Accidental Expenses
- Emergency Road/Air Ambulance
- Coma Benefit
- Family Transportation
- Adventure Sports
- Global Treatment
- Daily Cash Benefit
- And many more...

## Risk Classifications (AGP)

| Risk Class | Description | Loading |
|------------|-------------|---------|
| A | Low Risk | 0% |
| B | Medium Risk | 10% |
| C | High Risk | 25% |
| D | Very High Risk | 50% |

## Employment Type Loadings

| Employment Type | Loading |
|-----------------|---------|
| Salaried | 0% |
| Professional | 5% |
| Self employed | 10% |
| Business | 15% |
| Housewife | 0% |
| Student | 0% |
| Retired | 0% |

## Tenure Discounts

| Tenure | Discount |
|--------|----------|
| 1 Year | 0% |
| 2 Years | 5% |
| 3 Years | 7.5% |
| 4 Years | 10% |
| 5 Years | 12.5% |

## Return Structure

The function returns a comprehensive dictionary with:

```python
{
    'calculation_timestamp': '2024-01-15T10:30:00',
    'input_parameters': {...},
    'member_calculations': [
        {
            'member_type': 'Self',
            'age': 39,
            'annual_income': 1200000,
            'employment_type': 'Salaried',
            'risk_class': 'B',
            'sum_insured': {
                'ad_si': 2500000,
                'ptd_si': 2500000,
                'ppd_si': 2500000
            },
            'coverage_premiums': {...},
            'base_premium': 15000.0,
            'premium_breakdown': {...}
        }
    ],
    'policy_summary': {
        'total_members': 2,
        'tenure_years': 2,
        'base_premium': 25000.0,
        'total_loadings': 3500.0,
        'total_discounts': 1250.0,
        'premium_before_tax': 27250.0,
        'gst_amount': 4905.0,
        'final_premium': 32155.0
    },
    'coverage_details': {...},
    'premium_breakup': {...},
    'success': True
}
```

## Testing

Run the comprehensive test suite:

```bash
python test_calculate_workflow.py
```

This will run 5 different scenarios:
1. Single member - Basic coverage
2. Family - Comprehensive coverage
3. High-risk occupation - Maximum coverage
4. Complete family with children
5. Minimal coverage - Budget option

## File Dependencies

The calculator requires these JSON files in the same directory:
- `office_rates_1.json` - Base premium rates
- `office_rates_2.json` - Special coverage rates
- `coverageByAD_SI.json` - Coverage limits by AD SI
- `cal_operations.py` - Coverage calculation operations

## Example Scenarios

### Scenario 1: Young Professional
```python
members = [{
    'dob': '01/01/1995',
    'relationship': 'Self',
    'gender': 'Male',
    'occupation': 'Software Developer',
    'employmentType': 'Salaried',
    'annualIncome': 1000000,
    'riskClass': 'A'
}]

result = calculate_workflow(
    members=members,
    tenure_years=3,
    base_ad_si=2000000,
    online_discount_percent=3
)
# Expected: Lower premium due to young age, low risk, and online discount
```

### Scenario 2: High-Risk Business Owner
```python
members = [{
    'dob': '15/06/1975',
    'relationship': 'Self',
    'gender': 'Male',
    'occupation': 'Construction Business',
    'employmentType': 'Business',
    'annualIncome': 5000000,
    'riskClass': 'D'
}]

optional_coverages = {
    'Adventure Sports': {'selected': True, 'sum_insured': 0},
    'Loan Shield': {'selected': True, 'sum_insured': 10000000}
}

result = calculate_workflow(
    members=members,
    tenure_years=5,
    base_ad_si=10000000,
    optional_coverages=optional_coverages,
    loan_amount=10000000
)
# Expected: Higher premium due to high risk, business loading, but tenure discount
```

### Scenario 3: Family with Maximum Discounts
```python
members = [
    # Self, Spouse, 2 Children
]

result = calculate_workflow(
    members=members,
    tenure_years=5,
    base_ad_si=3000000,
    family_discount_percent=10,
    employee_discount_percent=5,
    online_discount_percent=3
)
# Expected: Significant savings from multiple discounts
```

## Notes

1. **Age Calculation**: Ages are calculated from DOB to current date
2. **SI Limits**: Sum Insured is subject to minimum/maximum limits per coverage
3. **Member Types**: Children get 25% of Self SI automatically
4. **GST**: 18% GST is automatically applied to final premium
5. **Rounding**: All monetary values are rounded to 2 decimal places

## Support

For questions or issues with the calculator, please refer to:
- The Excel file: `V2_Calculation Illustration Accident Super Guard Plus version.xlsx`
- Rate files: `office_rates_1.json`, `office_rates_2.json`
- Coverage operations: `cal_operations.py`