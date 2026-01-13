#!/usr/bin/env python3
"""
Test script for calculate_workflow function
Demonstrates various scenarios and use cases for Personal Accident insurance calculation
"""

import json
import pandas as pd
from calculate_workflow import calculate_workflow
from datetime import datetime


def print_detailed_results(result, title):
    """Print detailed calculation results"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    
    if not result.get('success', False):
        print("❌ Calculation failed!")
        return
    
    # Policy Summary
    summary = result['policy_summary']
    print(f"\n📋 POLICY SUMMARY")
    print(f"   Total Members: {summary['total_members']}")
    print(f"   Tenure: {summary['tenure_years']} years")
    print(f"   Base Premium: ₹{summary['base_premium']:,.2f}")
    print(f"   Total Loadings: ₹{summary['total_loadings']:,.2f}")
    print(f"   Total Discounts: ₹{summary['total_discounts']:,.2f}")
    print(f"   Premium before Tax: ₹{summary['premium_before_tax']:,.2f}")
    print(f"   GST (18%): ₹{summary['gst_amount']:,.2f}")
    print(f"   🎯 FINAL PREMIUM: ₹{summary['final_premium']:,.2f}")
    
    # Member Details
    print(f"\n👥 MEMBER CALCULATIONS")
    for member in result['member_calculations']:
        print(f"\n   {member['member_type']} (Age: {member['age']}, {member['employment_type']}, Risk: {member['risk_class']})")
        print(f"      Sum Insured - AD: ₹{member['sum_insured']['ad_si']:,.0f}")
        print(f"      Base Premium: ₹{member['base_premium']:,.2f}")
        
        breakdown = member['premium_breakdown']
        print(f"      Risk Loading ({breakdown['risk_loading_percent']}%): +₹{breakdown['risk_loading_amount']:,.2f}")
        print(f"      Occupation Loading ({breakdown['occupation_loading_percent']}%): +₹{breakdown['occupation_loading_amount']:,.2f}")
        print(f"      Tenure Discount ({breakdown['tenure_discount_percent']}%): -₹{breakdown['tenure_discount_amount']:,.2f}")
    
    # Coverage Details
    print(f"\n📊 COVERAGE BREAKDOWN")
    for member_type, details in result['coverage_details'].items():
        print(f"\n   {member_type}:")
        for coverage_name, coverage_info in details['coverages'].items():
            si = coverage_info['sum_insured']
            premium = coverage_info['premium']
            print(f"      {coverage_name}: ₹{si:,.0f} SI → ₹{premium:.2f} premium")
    
    # Premium Breakup
    breakup = result['premium_breakup']
    print(f"\n💰 PREMIUM BREAKUP")
    print(f"   Base Premium by Member:")
    for member, premium in breakup['base_premium_breakdown'].items():
        print(f"      {member}: ₹{premium:,.2f}")
    
    print(f"\n   Discounts Applied:")
    for discount_type, amount in breakup['discount_breakdown'].items():
        if amount > 0:
            print(f"      {discount_type.replace('_', ' ').title()}: -₹{amount:,.2f}")
    
    print(f"\n   Tax Calculation:")
    tax_info = breakup['tax_breakdown']
    print(f"      Premium before Tax: ₹{tax_info['premium_before_tax']:,.2f}")
    print(f"      GST (18%): ₹{tax_info['gst_18_percent']:,.2f}")
    print(f"      Final Premium: ₹{tax_info['final_premium']:,.2f}")


def test_scenario_1_single_member():
    """Test Scenario 1: Single member (Self only) - Basic coverage"""
    
    members = [
        {
            'dob': '15/03/1985',
            'relationship': 'Self',
            'gender': 'Male',
            'occupation': 'Software Engineer',
            'employmentType': 'Salaried',
            'annualIncome': 1200000,
            'riskClass': 'B'
        }
    ]
    
    # Basic coverage with some optional add-ons
    optional_coverages = {
        'Child Education Benefit': {'selected': True, 'sum_insured': 500000},
        'In-patient accidental hospitalization expenses': {'selected': True, 'sum_insured': 700000}
    }
    
    result = calculate_workflow(
        members=members,
        tenure_years=2,
        base_ad_si=2500000,  # 25 lakhs
        optional_coverages=optional_coverages,
        family_discount_percent=0,
        online_discount_percent=2  # 2% online discount
    )
    
    print_detailed_results(result, "SCENARIO 1: Single Member - Basic Coverage")
    return result


def test_scenario_2_family_comprehensive():
    """Test Scenario 2: Family (Self + Spouse) - Comprehensive coverage"""
    
    members = [
        {
            'dob': '02/01/1980',
            'relationship': 'Self',
            'gender': 'Male',
            'occupation': 'Business Owner',
            'employmentType': 'Self employed',
            'annualIncome': 2000000,
            'riskClass': 'B'
        },
        {
            'dob': '15/06/1983',
            'relationship': 'Spouse',
            'gender': 'Female',
            'occupation': 'Doctor',
            'employmentType': 'Professional',
            'annualIncome': 1500000,
            'riskClass': 'A'
        }
    ]
    
    # Comprehensive coverage
    optional_coverages = {
        'Child Education Benefit': {'selected': True, 'sum_insured': 500000},
        'Loan Shield': {'selected': True, 'sum_insured': 5000000},
        'Burns': {'selected': True, 'sum_insured': 750000},
        'Fractures': {'selected': True, 'sum_insured': 250000},
        'In-patient accidental hospitalization expenses': {'selected': True, 'sum_insured': 700000},
        'Public (Common Carrier Benefit)': {'selected': True, 'sum_insured': 2500000},
        'Adventure Sports': {'selected': True, 'sum_insured': 0},  # Loading-based
        'Global Treatment for Inpatient Accident Hospitalization': {'selected': True, 'sum_insured': 5000000}
    }
    
    result = calculate_workflow(
        members=members,
        tenure_years=3,
        base_ad_si=5000000,  # 50 lakhs
        optional_coverages=optional_coverages,
        family_discount_percent=5,  # 5% family discount
        employee_discount_percent=0,
        online_discount_percent=3,  # 3% online discount
        loan_amount=5000000
    )
    
    print_detailed_results(result, "SCENARIO 2: Family - Comprehensive Coverage")
    return result


def test_scenario_3_high_risk_occupation():
    """Test Scenario 3: High-risk occupation with maximum coverage"""
    
    members = [
        {
            'dob': '10/08/1975',
            'relationship': 'Self',
            'gender': 'Male',
            'occupation': 'Mining Engineer',
            'employmentType': 'Self employed',
            'annualIncome': 3000000,
            'riskClass': 'D'  # Highest risk class
        }
    ]
    
    # Maximum coverage options
    optional_coverages = {
        'Child Education Benefit': {'selected': True, 'sum_insured': 500000},
        'Loan Shield': {'selected': True, 'sum_insured': 6250000},  # Max loan shield
        'Burns': {'selected': True, 'sum_insured': 1000000},  # Max burns
        'Fractures': {'selected': True, 'sum_insured': 1000000},  # Max fractures
        'In-patient accidental hospitalization expenses': {'selected': True, 'sum_insured': 1000000},
        'Out-patient accidental expenses': {'selected': True, 'sum_insured': 100000},
        'Emergency Air Ambulance': {'selected': True, 'sum_insured': 2500000},
        'Adventure Sports': {'selected': True, 'sum_insured': 0},
        'Global Treatment for Inpatient Accident Hospitalization': {'selected': True, 'sum_insured': 5000000},
        'Accidental Hospitalization Daily Cash': {'selected': True, 'sum_insured': 3000}
    }
    
    result = calculate_workflow(
        members=members,
        tenure_years=5,  # Maximum tenure for discount
        base_ad_si=10000000,  # 1 crore (high coverage)
        optional_coverages=optional_coverages,
        family_discount_percent=0,
        employee_discount_percent=0,
        online_discount_percent=2,
        loan_amount=6250000
    )
    
    print_detailed_results(result, "SCENARIO 3: High-Risk Occupation - Maximum Coverage")
    return result


def test_scenario_4_family_with_children():
    """Test Scenario 4: Complete family with children"""
    
    members = [
        {
            'dob': '25/12/1978',
            'relationship': 'Self',
            'gender': 'Male',
            'occupation': 'Manager',
            'employmentType': 'Salaried',
            'annualIncome': 1800000,
            'riskClass': 'B'
        },
        {
            'dob': '08/09/1982',
            'relationship': 'Spouse',
            'gender': 'Female',
            'occupation': 'Teacher',
            'employmentType': 'Salaried',
            'annualIncome': 900000,
            'riskClass': 'A'
        },
        {
            'dob': '15/04/2010',
            'relationship': 'Son',
            'gender': 'Male',
            'occupation': 'Student',
            'employmentType': 'Student',
            'annualIncome': 0,
            'riskClass': 'A'
        },
        {
            'dob': '22/11/2012',
            'relationship': 'Daughter',
            'gender': 'Female',
            'occupation': 'Student',
            'employmentType': 'Student',
            'annualIncome': 0,
            'riskClass': 'A'
        }
    ]
    
    # Family-oriented coverage
    optional_coverages = {
        'Child Education Benefit': {'selected': True, 'sum_insured': 500000},
        'Burns': {'selected': True, 'sum_insured': 500000},
        'Fractures': {'selected': True, 'sum_insured': 500000},
        'In-patient accidental hospitalization expenses': {'selected': True, 'sum_insured': 500000},
        'Family Transportation': {'selected': True, 'sum_insured': 50000},
        'Marriage Expenses for Children': {'selected': True, 'sum_insured': 1000000}
    }
    
    result = calculate_workflow(
        members=members,
        tenure_years=3,
        base_ad_si=3000000,  # 30 lakhs
        optional_coverages=optional_coverages,
        family_discount_percent=10,  # Higher family discount for 4 members
        employee_discount_percent=5,  # Employee discount
        online_discount_percent=2
    )
    
    print_detailed_results(result, "SCENARIO 4: Complete Family with Children")
    return result


def test_scenario_5_minimal_coverage():
    """Test Scenario 5: Minimal coverage - Budget option"""
    
    members = [
        {
            'dob': '30/06/1990',
            'relationship': 'Self',
            'gender': 'Female',
            'occupation': 'Clerk',
            'employmentType': 'Salaried',
            'annualIncome': 600000,
            'riskClass': 'A'
        }
    ]
    
    # Minimal optional coverage
    optional_coverages = {
        'In-patient accidental hospitalization expenses': {'selected': True, 'sum_insured': 100000}
    }
    
    result = calculate_workflow(
        members=members,
        tenure_years=1,  # Short tenure
        base_ad_si=500000,  # 5 lakhs (minimum)
        optional_coverages=optional_coverages,
        family_discount_percent=0,
        employee_discount_percent=0,
        online_discount_percent=1
    )
    
    print_detailed_results(result, "SCENARIO 5: Minimal Coverage - Budget Option")
    return result


def compare_scenarios(results):
    """Compare all test scenarios"""
    
    print(f"\n{'='*80}")
    print("SCENARIO COMPARISON SUMMARY")
    print(f"{'='*80}")
    
    comparison_data = []
    
    for i, result in enumerate(results, 1):
        if result.get('success'):
            summary = result['policy_summary']
            member_count = summary['total_members']
            tenure = summary['tenure_years']
            base_premium = summary['base_premium']
            final_premium = summary['final_premium']
            
            # Get primary member details
            primary_member = result['member_calculations'][0]
            ad_si = primary_member['sum_insured']['ad_si']
            risk_class = primary_member['risk_class']
            employment = primary_member['employment_type']
            
            comparison_data.append({
                'Scenario': f"Scenario {i}",
                'Members': member_count,
                'Tenure': f"{tenure}Y",
                'AD SI': f"₹{ad_si/100000:.0f}L",
                'Risk Class': risk_class,
                'Employment': employment,
                'Base Premium': f"₹{base_premium:,.0f}",
                'Final Premium': f"₹{final_premium:,.0f}",
                'Premium per Lakh SI': f"₹{(final_premium/(ad_si/100000)):,.0f}"
            })
    
    # Create comparison table
    df = pd.DataFrame(comparison_data)
    print(df.to_string(index=False))
    
    print(f"\n📊 KEY INSIGHTS:")
    print(f"   • Highest Premium: {max(results, key=lambda x: x['policy_summary']['final_premium'] if x.get('success') else 0)['policy_summary']['final_premium']:,.0f}")
    print(f"   • Lowest Premium: {min(results, key=lambda x: x['policy_summary']['final_premium'] if x.get('success') else float('inf'))['policy_summary']['final_premium']:,.0f}")
    print(f"   • Average Premium: ₹{sum(r['policy_summary']['final_premium'] for r in results if r.get('success'))/len([r for r in results if r.get('success')]):,.0f}")


def save_results_to_json(results):
    """Save all test results to JSON file"""
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"calculate_workflow_test_results_{timestamp}.json"
    
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n💾 Test results saved to: {filename}")


def main():
    """Run all test scenarios"""
    
    print("🧮 PERSONAL ACCIDENT INSURANCE CALCULATOR")
    print("Testing calculate_workflow function with various scenarios")
    print(f"Test run timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Run all test scenarios
    results = []
    
    try:
        results.append(test_scenario_1_single_member())
        results.append(test_scenario_2_family_comprehensive())
        results.append(test_scenario_3_high_risk_occupation())
        results.append(test_scenario_4_family_with_children())
        results.append(test_scenario_5_minimal_coverage())
        
        # Compare all scenarios
        compare_scenarios(results)
        
        # Save results
        save_results_to_json(results)
        
        print(f"\n✅ All test scenarios completed successfully!")
        print(f"   Total scenarios tested: {len(results)}")
        print(f"   Successful calculations: {len([r for r in results if r.get('success')])}")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()