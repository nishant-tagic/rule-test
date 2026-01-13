#!/usr/bin/env python3
"""
TATA AIG Personal Accident Insurance Premium Calculator
Based on V2_Calculation Illustration Accident Super Guard Plus version.xlsx

This module provides a comprehensive calculate_workflow function that takes initial inputs
and calculates premiums for Personal Accident insurance based on:
- Risk class and occupation type
- Sum Insured ranges and coverage selections
- Age-based calculations
- Premium loadings and discounts
- Tenure-based adjustments
"""

import pandas as pd
import json
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, date
from cal_operations import CoverageCalculator


class PersonalAccidentCalculator:
    """
    Main calculator class for Personal Accident insurance premiums
    """
    
    def __init__(self):
        """Initialize calculator with rate tables and coverage data"""
        
        # Load rate tables from JSON files
        self.load_rate_tables()
        
        # Initialize coverage calculator
        self.coverage_calculator = CoverageCalculator()
        
        # Risk class mappings (AGP classifications)
        self.risk_class_loadings = {
            'A': 0,      # No loading
            'B': 10,     # 10% loading
            'C': 25,     # 25% loading
            'D': 50      # 50% loading
        }
        
        # Occupation type loadings
        self.occupation_loadings = {
            'Salaried': 0,
            'Self employed': 10,
            'Professional': 5,
            'Business': 15,
            'Housewife': 0,
            'Student': 0,
            'Retired': 0
        }
        
        # Tenure discounts
        self.tenure_discounts = {
            1: 0,
            2: 5,
            3: 7.5,
            4: 10,
            5: 12.5
        }
        
        # Age-based multipliers for different member types
        self.age_multipliers = {
            'Self': {
                'min_age': 18,
                'max_age': 65,
                'base_multiplier': 1.0
            },
            'Spouse': {
                'min_age': 18,
                'max_age': 65,
                'base_multiplier': 1.0
            },
            'Dependent_Child': {
                'min_age': 3,
                'max_age': 25,
                'base_multiplier': 0.25  # 25% of Self SI
            }
        }

    def load_rate_tables(self):
        """Load rate tables from JSON files"""
        try:
            # Load office rates
            with open('office_rates_1.json', 'r') as f:
                self.office_rates_1 = json.load(f)
            
            with open('office_rates_2.json', 'r') as f:
                self.office_rates_2 = json.load(f)
            
            # Load coverage by AD SI mapping
            with open('coverageByAD_SI.json', 'r') as f:
                self.coverage_by_ad_si = json.load(f)['coverageByAD_SI']
            
        except FileNotFoundError as e:
            print(f"Warning: Could not load rate file {e.filename}. Using default rates.")
            self.office_rates_1 = {}
            self.office_rates_2 = {}
            self.coverage_by_ad_si = []

    def calculate_age(self, dob: str) -> int:
        """Calculate age from date of birth string"""
        try:
            if isinstance(dob, str):
                # Handle different date formats
                for fmt in ('%d/%m/%Y', '%Y-%m-%d', '%m/%d/%Y'):
                    try:
                        birth_date = datetime.strptime(dob, fmt).date()
                        break
                    except ValueError:
                        continue
                else:
                    raise ValueError(f"Invalid date format: {dob}")
            else:
                birth_date = dob
            
            today = date.today()
            age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
            return age
        except Exception as e:
            print(f"Error calculating age for {dob}: {e}")
            return 30  # Default age

    def get_coverage_limits_by_ad_si(self, ad_si_lakhs: float) -> Dict[str, Any]:
        """Get coverage limits based on AD SI from the coverage master"""
        
        # Find the appropriate range in coverage_by_ad_si
        for range_data in self.coverage_by_ad_si:
            ad_range = range_data['AD_SI']
            
            # Handle different range formats
            if '-' in str(ad_range):
                if ad_range == "0.01-4.99":
                    min_val, max_val = 0.01, 4.99
                elif ad_range == "51-100":
                    min_val, max_val = 51, 100
                elif ad_range == "101-150":
                    min_val, max_val = 101, 150
                elif ad_range == "151-200":
                    min_val, max_val = 151, 200
                elif ad_range == "201-250":
                    min_val, max_val = 201, 250
                elif ad_range == "251-300":
                    min_val, max_val = 251, 300
                elif ad_range == "301-350":
                    min_val, max_val = 301, 350
                elif ad_range == "351-400":
                    min_val, max_val = 351, 400
                elif ad_range == "401-450":
                    min_val, max_val = 401, 450
                elif ad_range == "451-500":
                    min_val, max_val = 451, 500
                elif ad_range == "501-2500":
                    min_val, max_val = 501, 2500
                else:
                    continue
                
                if min_val <= ad_si_lakhs <= max_val:
                    return range_data
            else:
                # Single value ranges
                try:
                    single_val = float(ad_range)
                    if ad_si_lakhs == single_val:
                        return range_data
                except ValueError:
                    continue
        
        # Default to highest range if not found
        return self.coverage_by_ad_si[-1] if self.coverage_by_ad_si else {}

    def calculate_base_premium(self, coverage_name: str, sum_insured: float, 
                             rate_type: str = "Per Lakh") -> float:
        """Calculate base premium for a coverage"""
        
        # Get rate from office_rates_1
        coverage_rates = self.office_rates_1.get(coverage_name, {})
        
        if not coverage_rates:
            return 0.0
        
        # Determine which rate to use based on SI
        si_crores = sum_insured / 10000000  # Convert to crores
        
        if si_crores < 5:
            rate = coverage_rates.get('officePremiumBelow5Cr', 0)
        else:
            rate = coverage_rates.get('officePremiumAboveOrEqual5Cr', 0)
        
        if rate is None or rate == 0:
            rate = coverage_rates.get('riskPremium', 0)
        
        if isinstance(rate, str) and "Refer Below Table" in rate:
            # Handle special cases from office_rates_2
            return self.get_special_rate_premium(coverage_name, sum_insured)
        
        # Calculate premium based on rate type
        if rate_type == "Per Lakh":
            si_lakhs = sum_insured / 100000
            return si_lakhs * rate
        elif rate_type == "Absolute":
            return rate
        elif rate_type == "Per Mile":
            # For per mile rates, assume 1 mile = 1 unit
            return rate
        else:
            return 0.0

    def get_special_rate_premium(self, coverage_name: str, sum_insured: float) -> float:
        """Get premium for coverages with special rate tables"""
        
        # Map coverage names to office_rates_2 keys
        coverage_mapping = {
            'Temporary Total Disability': 'temporary_total_disability',
            'Out-patient accidental expenses': 'outpatient_accidental',
            'In-patient accidental hospitalization expenses': 'inpatient_accidental',
            'Emergency Road Ambulance': 'emergency_road_ambulance',
            'Emergency Air Ambulance': 'emergency_air_ambulance',
            'Family Transportation': 'family_transportation',
            'Physiotherapy Benefit': 'physiotherapy',
            'Bereavement and Trauma Counselling Benefit': 'bereavement_counselling',
            'Adventure Sports': 'adventure_sports_loading',
            'Pet Care': 'pet_care',
            'Accidental Hospitalization Daily Cash': 'accidental_daily_cash',
            'Transportation of Imported Medicines': 'imported_medicine_transport',
            'Trip Cancellation': 'trip_cancellation',
            'Trip Interruption': 'trip_interruption',
            'Missed Connection': 'missed_connection',
            'Accommodation Extension': 'accommodation_extension',
            'Global Treatment for Inpatient Accident Hospitalization': 'global_inpatient_treatment',
            'Personal Effects – Damage to Portable Electronics': 'personal_effects'
        }
        
        rate_key = coverage_mapping.get(coverage_name)
        if not rate_key or rate_key not in self.office_rates_2:
            return 0.0
        
        rate_data = self.office_rates_2[rate_key]
        
        # Handle different rate structures
        if isinstance(rate_data, dict):
            # Find closest sum insured match
            si_str = str(int(sum_insured))
            if si_str in rate_data:
                return rate_data[si_str]
            
            # For ranges, find the closest match
            available_sis = [int(k) for k in rate_data.keys() if k.isdigit()]
            if available_sis:
                closest_si = min(available_sis, key=lambda x: abs(x - sum_insured))
                return rate_data[str(closest_si)]
        
        return 0.0

    def calculate_member_premium(self, member_data: Dict[str, Any], 
                               base_coverages: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate premium for a single member"""
        
        member_type = member_data.get('relationship', 'Self')
        if member_type not in ['Self', 'Spouse']:
            member_type = 'Dependent_Child'
        
        age = self.calculate_age(member_data.get('dob', '01/01/1990'))
        annual_income = member_data.get('annualIncome', 1000000)
        employment_type = member_data.get('employmentType', 'Salaried')
        risk_class = member_data.get('riskClass', 'B')  # Default to B
        
        # Get base SI values
        ad_si = base_coverages.get('ad_si', 2500000)  # Default 25 lakhs
        ptd_si = base_coverages.get('ptd_si', ad_si)
        ppd_si = base_coverages.get('ppd_si', ad_si)
        
        # Apply member type multipliers
        if member_type == 'Spouse':
            # Spouse typically gets same as Self or slightly reduced
            spouse_multiplier = base_coverages.get('spouse_multiplier', 1.0)
            ad_si *= spouse_multiplier
            ptd_si *= spouse_multiplier
            ppd_si *= spouse_multiplier
        elif member_type == 'Dependent_Child':
            # Children get 25% of Self SI
            child_multiplier = 0.25
            ad_si *= child_multiplier
            ptd_si *= child_multiplier
            ppd_si *= child_multiplier
        
        # Calculate individual coverage premiums
        coverage_premiums = {}
        total_premium = 0.0
        
        # Core coverages
        core_coverages = [
            ('Accidental Death', ad_si, 'Per Lakh'),
            ('Permanent Total Disability', ptd_si, 'Per Lakh'),
            ('Permanent Partial Disability', ppd_si, 'Per Lakh')
        ]
        
        for coverage_name, si, rate_type in core_coverages:
            premium = self.calculate_base_premium(coverage_name, si, rate_type)
            coverage_premiums[coverage_name] = {
                'sum_insured': si,
                'premium': premium,
                'rate_type': rate_type
            }
            total_premium += premium
        
        # TTD calculation (income-linked)
        if annual_income > 0:
            weekly_income = annual_income / 52
            ttd_weeks = base_coverages.get('ttd_weeks', 104)  # 2 years default
            ttd_si = min(weekly_income * ttd_weeks, 3500000)  # Cap at 35 lakhs
            
            # Get TTD premium from special rates
            ttd_premium = self.get_ttd_premium(ttd_si, ttd_weeks, True)  # Income linked
            coverage_premiums['Temporary Total Disability'] = {
                'sum_insured': ttd_si,
                'premium': ttd_premium,
                'rate_type': 'Per Lakh',
                'weekly_amount': weekly_income,
                'weeks': ttd_weeks
            }
            total_premium += ttd_premium
        
        # Optional coverages based on selections
        optional_coverages = base_coverages.get('optional_coverages', {})
        
        for coverage_name, coverage_config in optional_coverages.items():
            if coverage_config.get('selected', False):
                si = coverage_config.get('sum_insured', 0)
                rate_type = coverage_config.get('rate_type', 'Per Lakh')
                
                premium = self.calculate_base_premium(coverage_name, si, rate_type)
                coverage_premiums[coverage_name] = {
                    'sum_insured': si,
                    'premium': premium,
                    'rate_type': rate_type
                }
                total_premium += premium
        
        return {
            'member_type': member_type,
            'age': age,
            'annual_income': annual_income,
            'employment_type': employment_type,
            'risk_class': risk_class,
            'sum_insured': {
                'ad_si': ad_si,
                'ptd_si': ptd_si,
                'ppd_si': ppd_si
            },
            'coverage_premiums': coverage_premiums,
            'base_premium': total_premium
        }

    def get_ttd_premium(self, ttd_si: float, weeks: int, income_linked: bool = True) -> float:
        """Calculate TTD premium based on weeks and type"""
        
        ttd_rates = self.office_rates_2.get('temporary_total_disability', {})
        
        if income_linked:
            rate_table = ttd_rates.get('income_linked', {})
        else:
            rate_table = ttd_rates.get('non_income_linked', {})
        
        # Determine week range
        if weeks <= 24:
            week_key = '2-24_weeks'
        elif weeks <= 48:
            week_key = '24-48_weeks'
        elif weeks <= 72:
            week_key = '48-72_weeks'
        else:
            week_key = '72_plus_weeks'
        
        rate_data = rate_table.get(week_key, {})
        
        # Use office premium based on SI
        si_crores = ttd_si / 10000000
        if si_crores < 5:
            rate = rate_data.get('office_premium_lt_5cr', 0)
        else:
            rate = rate_data.get('office_premium_ge_5cr', 0)
        
        # TTD rates are typically absolute values
        return rate

    def apply_loadings_and_discounts(self, base_premium: float, 
                                   member_data: Dict[str, Any],
                                   policy_data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply risk class loadings, occupation loadings, and tenure discounts"""
        
        risk_class = member_data.get('risk_class', 'B')
        employment_type = member_data.get('employment_type', 'Salaried')
        tenure = policy_data.get('tenure', 1)
        
        # Start with base premium
        current_premium = base_premium
        
        # Apply risk class loading
        risk_loading_percent = self.risk_class_loadings.get(risk_class, 10)
        risk_loading_amount = current_premium * (risk_loading_percent / 100)
        current_premium += risk_loading_amount
        
        # Apply occupation loading
        occupation_loading_percent = self.occupation_loadings.get(employment_type, 0)
        occupation_loading_amount = current_premium * (occupation_loading_percent / 100)
        current_premium += occupation_loading_amount
        
        # Apply tenure discount
        tenure_discount_percent = self.tenure_discounts.get(tenure, 0)
        tenure_discount_amount = current_premium * (tenure_discount_percent / 100)
        current_premium -= tenure_discount_amount
        
        # Apply family discount if multiple members
        family_discount_percent = policy_data.get('family_discount_percent', 0)
        family_discount_amount = current_premium * (family_discount_percent / 100)
        current_premium -= family_discount_amount
        
        return {
            'base_premium': base_premium,
            'risk_loading_percent': risk_loading_percent,
            'risk_loading_amount': risk_loading_amount,
            'occupation_loading_percent': occupation_loading_percent,
            'occupation_loading_amount': occupation_loading_amount,
            'tenure_discount_percent': tenure_discount_percent,
            'tenure_discount_amount': tenure_discount_amount,
            'family_discount_percent': family_discount_percent,
            'family_discount_amount': family_discount_amount,
            'final_premium': current_premium
        }


def calculate_workflow(
    # Member details
    members: List[Dict[str, Any]],
    
    # Policy details
    tenure_years: int = 2,
    policy_start_date: str = "01/01/2025",
    
    # Coverage selections
    base_ad_si: float = 2500000,  # 25 lakhs default
    base_ptd_si: Optional[float] = None,
    base_ppd_si: Optional[float] = None,
    
    # Optional coverage selections
    optional_coverages: Optional[Dict[str, Any]] = None,
    
    # Discounts and loadings
    family_discount_percent: float = 0,
    employee_discount_percent: float = 0,
    online_discount_percent: float = 0,
    
    # Additional parameters
    loan_amount: Optional[float] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Main workflow function to calculate Personal Accident insurance premiums
    
    Args:
        members: List of member dictionaries with keys:
                - dob: Date of birth (DD/MM/YYYY or YYYY-MM-DD)
                - relationship: 'Self', 'Spouse', 'Son', 'Daughter', etc.
                - gender: 'Male' or 'Female'
                - occupation: Occupation string
                - employmentType: 'Salaried', 'Self employed', etc.
                - annualIncome: Annual income in rupees
                - riskClass: 'A', 'B', 'C', 'D' (optional, will be determined from occupation)
        
        tenure_years: Policy tenure (1-5 years)
        policy_start_date: Policy start date
        
        base_ad_si: Base Accidental Death Sum Insured
        base_ptd_si: Base Permanent Total Disability SI (defaults to AD SI)
        base_ppd_si: Base Permanent Partial Disability SI (defaults to PTD SI)
        
        optional_coverages: Dictionary of optional coverage selections:
                          - 'Child Education Benefit': {'selected': True, 'sum_insured': 500000}
                          - 'Loan Shield': {'selected': True, 'sum_insured': 5000000}
                          - 'Burns': {'selected': True, 'sum_insured': 750000}
                          - etc.
        
        family_discount_percent: Family discount percentage
        employee_discount_percent: Employee discount percentage  
        online_discount_percent: Online discount percentage
        
        loan_amount: Outstanding loan amount for Loan Shield calculation
        
    Returns:
        Dictionary containing:
        - member_calculations: Individual member premium calculations
        - policy_summary: Overall policy premium summary
        - coverage_details: Detailed coverage breakdown
        - premium_breakup: Premium calculation steps
    """
    
    # Initialize calculator
    calculator = PersonalAccidentCalculator()
    
    # Set defaults
    if base_ptd_si is None:
        base_ptd_si = base_ad_si
    if base_ppd_si is None:
        base_ppd_si = base_ptd_si
    
    if optional_coverages is None:
        optional_coverages = {}
    
    # Prepare base coverage configuration
    base_coverages = {
        'ad_si': base_ad_si,
        'ptd_si': base_ptd_si,
        'ppd_si': base_ppd_si,
        'spouse_multiplier': 1.0,  # Spouse gets same SI as Self
        'ttd_weeks': 104,  # 2 years
        'optional_coverages': optional_coverages
    }
    
    # Policy configuration
    policy_data = {
        'tenure': tenure_years,
        'policy_start_date': policy_start_date,
        'family_discount_percent': family_discount_percent,
        'employee_discount_percent': employee_discount_percent,
        'online_discount_percent': online_discount_percent,
        'loan_amount': loan_amount
    }
    
    # Calculate for each member
    member_calculations = []
    total_base_premium = 0.0
    
    for member in members:
        # Calculate member premium
        member_calc = calculator.calculate_member_premium(member, base_coverages)
        
        # Apply loadings and discounts
        premium_breakdown = calculator.apply_loadings_and_discounts(
            member_calc['base_premium'], 
            member_calc, 
            policy_data
        )
        
        member_calc['premium_breakdown'] = premium_breakdown
        member_calculations.append(member_calc)
        total_base_premium += member_calc['base_premium']
    
    # Calculate family-level adjustments
    family_base_premium = sum(m['base_premium'] for m in member_calculations)
    
    # Apply family-level discounts
    family_discount_amount = family_base_premium * (family_discount_percent / 100)
    employee_discount_amount = family_base_premium * (employee_discount_percent / 100)
    online_discount_amount = family_base_premium * (online_discount_percent / 100)
    
    total_discount = family_discount_amount + employee_discount_amount + online_discount_amount
    
    # Calculate final premium
    final_premium_before_tax = family_base_premium - total_discount
    
    # Apply GST (18%)
    gst_amount = final_premium_before_tax * 0.18
    final_premium_with_tax = final_premium_before_tax + gst_amount
    
    # Prepare summary
    policy_summary = {
        'total_members': len(members),
        'tenure_years': tenure_years,
        'base_premium': family_base_premium,
        'total_loadings': sum(m['premium_breakdown']['risk_loading_amount'] + 
                            m['premium_breakdown']['occupation_loading_amount'] 
                            for m in member_calculations),
        'total_discounts': total_discount,
        'family_discount_amount': family_discount_amount,
        'employee_discount_amount': employee_discount_amount,
        'online_discount_amount': online_discount_amount,
        'premium_before_tax': final_premium_before_tax,
        'gst_amount': gst_amount,
        'final_premium': final_premium_with_tax
    }
    
    # Coverage details summary
    coverage_details = {}
    for member_calc in member_calculations:
        member_type = member_calc['member_type']
        coverage_details[member_type] = {
            'sum_insured': member_calc['sum_insured'],
            'coverages': member_calc['coverage_premiums']
        }
    
    # Premium breakup
    premium_breakup = {
        'base_premium_breakdown': {
            member['member_type']: member['base_premium'] 
            for member in member_calculations
        },
        'loading_breakdown': {
            member['member_type']: {
                'risk_loading': member['premium_breakdown']['risk_loading_amount'],
                'occupation_loading': member['premium_breakdown']['occupation_loading_amount']
            }
            for member in member_calculations
        },
        'discount_breakdown': {
            'family_discount': family_discount_amount,
            'employee_discount': employee_discount_amount,
            'online_discount': online_discount_amount,
            'tenure_discount': sum(m['premium_breakdown']['tenure_discount_amount'] 
                                 for m in member_calculations)
        },
        'tax_breakdown': {
            'premium_before_tax': final_premium_before_tax,
            'gst_18_percent': gst_amount,
            'final_premium': final_premium_with_tax
        }
    }
    
    return {
        'calculation_timestamp': datetime.now().isoformat(),
        'input_parameters': {
            'members': members,
            'tenure_years': tenure_years,
            'base_coverages': base_coverages,
            'policy_data': policy_data
        },
        'member_calculations': member_calculations,
        'policy_summary': policy_summary,
        'coverage_details': coverage_details,
        'premium_breakup': premium_breakup,
        'success': True
    }


# Example usage and testing
if __name__ == "__main__":
    # Example 1: Single member (Self only)
    print("Example 1: Single Member Calculation")
    print("=" * 50)
    
    single_member = [
        {
            'dob': '02/01/1990',
            'relationship': 'Self',
            'gender': 'Male',
            'occupation': 'Software Engineer',
            'employmentType': 'Salaried',
            'annualIncome': 1200000,
            'riskClass': 'B'
        }
    ]
    
    optional_coverages_example = {
        'Child Education Benefit': {'selected': True, 'sum_insured': 500000},
        'Loan Shield': {'selected': True, 'sum_insured': 5000000},
        'Burns': {'selected': True, 'sum_insured': 750000},
        'Fractures': {'selected': True, 'sum_insured': 250000}
    }
    
    result1 = calculate_workflow(
        members=single_member,
        tenure_years=2,
        base_ad_si=2500000,  # 25 lakhs
        optional_coverages=optional_coverages_example,
        family_discount_percent=0,
        loan_amount=5000000
    )
    
    print(f"Final Premium: ₹{result1['policy_summary']['final_premium']:,.2f}")
    print(f"Base Premium: ₹{result1['policy_summary']['base_premium']:,.2f}")
    print(f"GST: ₹{result1['policy_summary']['gst_amount']:,.2f}")
    print()
    
    # Example 2: Family (Self + Spouse)
    print("Example 2: Family Calculation")
    print("=" * 50)
    
    family_members = [
        {
            'dob': '02/01/1985',
            'relationship': 'Self',
            'gender': 'Male',
            'occupation': 'Business Owner',
            'employmentType': 'Self employed',
            'annualIncome': 1500000,
            'riskClass': 'B'
        },
        {
            'dob': '15/06/1988',
            'relationship': 'Spouse',
            'gender': 'Female',
            'occupation': 'Teacher',
            'employmentType': 'Salaried',
            'annualIncome': 800000,
            'riskClass': 'A'
        }
    ]
    
    result2 = calculate_workflow(
        members=family_members,
        tenure_years=3,
        base_ad_si=5000000,  # 50 lakhs
        optional_coverages=optional_coverages_example,
        family_discount_percent=5,  # 5% family discount
        online_discount_percent=2   # 2% online discount
    )
    
    print(f"Final Premium: ₹{result2['policy_summary']['final_premium']:,.2f}")
    print(f"Total Members: {result2['policy_summary']['total_members']}")
    print(f"Family Discount: ₹{result2['policy_summary']['family_discount_amount']:,.2f}")
    print()
    
    # Print detailed breakdown for first example
    print("Detailed Premium Breakdown (Example 1):")
    print("-" * 40)
    for member in result1['member_calculations']:
        print(f"\n{member['member_type']} (Age: {member['age']}):")
        print(f"  Base Premium: ₹{member['base_premium']:,.2f}")
        print(f"  Risk Loading ({member['premium_breakdown']['risk_loading_percent']}%): ₹{member['premium_breakdown']['risk_loading_amount']:,.2f}")
        print(f"  Occupation Loading ({member['premium_breakdown']['occupation_loading_percent']}%): ₹{member['premium_breakdown']['occupation_loading_amount']:,.2f}")
        print(f"  Tenure Discount ({member['premium_breakdown']['tenure_discount_percent']}%): -₹{member['premium_breakdown']['tenure_discount_amount']:,.2f}")