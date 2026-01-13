#!/usr/bin/env python3
"""
Simple test for calculate_workflow function
"""

import json
from datetime import datetime, date

# Simple test without external JSON dependencies
def simple_calculate_workflow_test():
    """Test the calculate_workflow function with minimal dependencies"""
    
    # Mock data for testing
    mock_office_rates_1 = {
        "Accidental Death": {
            "rate": "Per Lakh",
            "riskPremium": 41.46,
            "officePremiumBelow5Cr": 75.38,
            "officePremiumAboveOrEqual5Cr": 82.92
        },
        "Permanent Total Disability": {
            "rate": "Per Lakh",
            "riskPremium": 3.46,
            "officePremiumBelow5Cr": 6.28,
            "officePremiumAboveOrEqual5Cr": 6.91
        },
        "Permanent Partial Disability": {
            "rate": "Per Lakh",
            "riskPremium": 3.48,
            "officePremiumBelow5Cr": 6.32,
            "officePremiumAboveOrEqual5Cr": 6.96
        }
    }
    
    mock_office_rates_2 = {
        "temporary_total_disability": {
            "income_linked": {
                "72_plus_weeks": {
                    "office_premium_lt_5cr": 3862,
                    "office_premium_ge_5cr": 4248
                }
            }
        }
    }
    
    mock_coverage_by_ad_si = [
        {
            "AD_SI": "25",
            "inPatient": 1,
            "TTD_SI": 0.25
        }
    ]
    
    # Create mock JSON files
    with open('office_rates_1.json', 'w') as f:
        json.dump(mock_office_rates_1, f, indent=2)
    
    with open('office_rates_2.json', 'w') as f:
        json.dump(mock_office_rates_2, f, indent=2)
    
    with open('coverageByAD_SI.json', 'w') as f:
        json.dump({"coverageByAD_SI": mock_coverage_by_ad_si}, f, indent=2)
    
    # Now test the function
    try:
        from calculate_workflow import calculate_workflow
        
        # Test data
        members = [{
            'dob': '15/03/1985',
            'relationship': 'Self',
            'gender': 'Male',
            'occupation': 'Software Engineer',
            'employmentType': 'Salaried',
            'annualIncome': 1200000,
            'riskClass': 'B'
        }]
        
        result = calculate_workflow(
            members=members,
            tenure_years=2,
            base_ad_si=2500000
        )
        
        print('✅ Function executed successfully!')
        print(f'Final Premium: ₹{result["policy_summary"]["final_premium"]:,.2f}')
        print(f'Base Premium: ₹{result["policy_summary"]["base_premium"]:,.2f}')
        print(f'Members: {result["policy_summary"]["total_members"]}')
        print(f'Success: {result["success"]}')
        
        # Print some details
        member_calc = result['member_calculations'][0]
        print(f'\nMember Details:')
        print(f'  Age: {member_calc["age"]}')
        print(f'  Risk Class: {member_calc["risk_class"]}')
        print(f'  AD SI: ₹{member_calc["sum_insured"]["ad_si"]:,.0f}')
        print(f'  Base Premium: ₹{member_calc["base_premium"]:,.2f}')
        
        return True
        
    except Exception as e:
        print(f'❌ Error: {e}')
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    simple_calculate_workflow_test()