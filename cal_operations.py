"""
Coverage Calculation Operations
Performs coverage calculations based on member type, SI ranges, and coverage master rules
"""

import json
from typing import Dict, Any, List, Optional, Union


class CoverageCalculator:
    """
    Handles all coverage calculations for Personal Accident insurance
    Based on coverage master rules and member-specific criteria
    """
    
    def __init__(self, coverage_master_data: Optional[Dict] = None):
        """
        Initialize calculator with coverage master data
        
        Args:
            coverage_master_data: Dictionary containing coverage master rules
        """
        self.coverage_master = coverage_master_data or {}
        
        # Default SI ranges
        self.SI_RANGES = {
            'min': 0,
            'max': 25_00_00_000  # 25 crores
        }
        
        # User selectable options for various coverages
        self.USER_SELECTABLE_OPTIONS = {
            'fractures': [50_000, 1_00_000, 2_50_000, 5_00_000, 7_50_000, 10_00_000],
            'burns': [50_000, 1_00_000, 2_50_000, 5_00_000, 7_50_000, 10_00_000],
            'daily_cash': [1_000, 1_500, 3_000],
            'pet_care': [1_000, 2_000],
            'trip_cancellation': [3_000, 5_000],
            'trip_interruption': [3_000, 5_000],
            'missed_connection': [1_000, 2_000, 3_000],
            'accommodation_extension': [3_000, 5_000],
            'global_treatment': [5_00_000, 10_00_000, 15_00_000, 20_00_000, 25_00_000, 
                               30_00_000, 35_00_000, 40_00_000, 45_00_000, 50_00_000],
            'personal_effects': [50_000, 1_00_000]
        }

    def calculate_coverage_si(self, 
                            coverage_type: str,
                            member_type: str,
                            ad_si: float,
                            ptd_si: Optional[float] = None,
                            ppd_si: Optional[float] = None,
                            annual_income: Optional[float] = None,
                            loan_amount: Optional[float] = None,
                            user_selected_si: Optional[float] = None,
                            **kwargs) -> Dict[str, Any]:
        """
        Calculate Sum Insured for a specific coverage type and member
        
        Args:
            coverage_type: Type of coverage (e.g., 'AD', 'PTD', 'PPD', etc.)
            member_type: 'Self', 'Spouse', 'Dependent_Child'
            ad_si: Accidental Death Sum Insured
            ptd_si: Permanent Total Disability Sum Insured
            ppd_si: Permanent Partial Disability Sum Insured
            annual_income: Annual income for TTD calculations
            loan_amount: Loan amount for loan shield
            user_selected_si: User selected SI for absolute coverages
            **kwargs: Additional parameters
            
        Returns:
            Dictionary with calculated SI, limits, and applicable ranges
        """
        
        # Map coverage types to calculation methods
        coverage_methods = {
            'AD': self._calculate_ad_si,
            'PTD': self._calculate_ptd_si,
            'PPD': self._calculate_ppd_si,
            'TTD_LINKED': self._calculate_ttd_linked_si,
            'TTD_NON_LINKED': self._calculate_ttd_non_linked_si,
            'OUT_PATIENT': self._calculate_outpatient_si,
            'IN_PATIENT': self._calculate_inpatient_si,
            'COMA_BENEFIT': self._calculate_coma_benefit_si,
            'CHILD_EDUCATION': self._calculate_child_education_si,
            'LOAN_SHIELD': self._calculate_loan_shield_si,
            'EMERGENCY_ROAD_AMBULANCE': self._calculate_emergency_road_ambulance_si,
            'EMERGENCY_AIR_AMBULANCE': self._calculate_emergency_air_ambulance_si,
            'EXTERNAL_PROSTHETICS': self._calculate_external_prosthetics_si,
            'FRACTURES': self._calculate_fractures_si,
            'BURNS': self._calculate_burns_si,
            'FAMILY_TRANSPORTATION': self._calculate_family_transportation_si,
            'REPATRIATION': self._calculate_repatriation_si,
            'HOME_ALTERATION': self._calculate_home_alteration_si,
            'PREMIUM_BENEFIT': self._calculate_premium_benefit_si,
            'SPECIAL_CHILD_CARE': self._calculate_special_child_care_si,
            'SURVIVING_CHILD': self._calculate_surviving_child_si,
            'PHYSIOTHERAPY': self._calculate_physiotherapy_si,
            'FUNERAL': self._calculate_funeral_si,
            'BEREAVEMENT_COUNSELLING': self._calculate_bereavement_counselling_si,
            'MARRIAGE_EXPENSES': self._calculate_marriage_expenses_si,
            'PUBLIC_CARRIER': self._calculate_public_carrier_si,
            'ADVENTURE_SPORTS': self._calculate_adventure_sports_si,
            'PARENTAL_CARE': self._calculate_parental_care_si,
            'PET_CARE': self._calculate_pet_care_si,
            'PROLONGED_HOSPITALIZATION': self._calculate_prolonged_hospitalization_si,
            'RESTORE_BENEFIT': self._calculate_restore_benefit_si,
            'DAILY_CASH': self._calculate_daily_cash_si,
            'EMI_PROTECT': self._calculate_emi_protect_si,
            'TRANSPORTATION_MEDICINES': self._calculate_transportation_medicines_si,
            'TRIP_CANCELLATION': self._calculate_trip_cancellation_si,
            'TRIP_INTERRUPTION': self._calculate_trip_interruption_si,
            'MISSED_CONNECTION': self._calculate_missed_connection_si,
            'ACCOMMODATION_EXTENSION': self._calculate_accommodation_extension_si,
            'GLOBAL_TREATMENT': self._calculate_global_treatment_si,
            'PERSONAL_EFFECTS': self._calculate_personal_effects_si
        }
        
        if coverage_type not in coverage_methods:
            return {
                'error': f'Unknown coverage type: {coverage_type}',
                'calculated_si': 0,
                'si_range_from': 0,
                'si_range_to': 0
            }
        
        return coverage_methods[coverage_type](
            member_type, ad_si, ptd_si, ppd_si, annual_income, 
            loan_amount, user_selected_si, **kwargs
        )

    def _get_coverage_master_value(self, coverage_type: str, field: str, default: Any = None) -> Any:
        """Get value from coverage master data"""
        if not self.coverage_master:
            return default
        return self.coverage_master.get(coverage_type, {}).get(field, default)

    def _calculate_ad_si(self, member_type: str, ad_si: float, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Accidental Death Sum Insured"""
        multiplier = self._get_coverage_master_value('AD', 'multiplier', 1.0)
        max_limit = self._get_coverage_master_value('AD', 'max_limit', 25_00_00_000)
        
        if member_type == 'Self':
            calculated_si = min(ad_si * multiplier, max_limit)
        elif member_type == 'Spouse':
            spouse_percentage = self._get_coverage_master_value('AD', 'spouse_percentage', 100)
            spouse_max = self._get_coverage_master_value('AD', 'spouse_max_limit', max_limit)
            calculated_si = min((ad_si * spouse_percentage / 100), spouse_max)
        else:  # Dependent Child
            calculated_si = min(ad_si * 0.25, 25_00_000)  # 25% of Self AD SI, max 25 lac
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 25_00_00_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_ptd_si(self, member_type: str, ad_si: float, ptd_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Permanent Total Disability Sum Insured"""
        if ptd_si is None:
            ptd_si = ad_si  # Assume PTD SI equals AD SI if not provided
            
        multiplier = self._get_coverage_master_value('PTD', 'multiplier', 1.0)
        max_limit = self._get_coverage_master_value('PTD', 'max_limit', 25_00_00_000)
        
        if member_type == 'Self':
            calculated_si = min(ptd_si * multiplier, max_limit)
        elif member_type == 'Spouse':
            spouse_percentage = self._get_coverage_master_value('PTD', 'spouse_percentage', 100)
            spouse_max = self._get_coverage_master_value('PTD', 'spouse_max_limit', max_limit)
            calculated_si = min((ptd_si * spouse_percentage / 100), spouse_max)
        else:  # Dependent Child
            calculated_si = min(ptd_si * 0.25, 25_00_000)  # 25% of Self PTD SI, max 25 lac
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 25_00_00_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_ppd_si(self, member_type: str, ad_si: float, ptd_si: float = None, ppd_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Permanent Partial Disability Sum Insured"""
        if ppd_si is None:
            ppd_si = ptd_si or ad_si  # Assume PPD SI equals PTD or AD SI if not provided
            
        multiplier = self._get_coverage_master_value('PPD', 'multiplier', 1.0)
        max_limit = self._get_coverage_master_value('PPD', 'max_limit', 25_00_00_000)
        
        if member_type == 'Self':
            calculated_si = min(ppd_si * multiplier, max_limit)
        elif member_type == 'Spouse':
            spouse_percentage = self._get_coverage_master_value('PPD', 'spouse_percentage', 100)
            spouse_max = self._get_coverage_master_value('PPD', 'spouse_max_limit', max_limit)
            calculated_si = min((ppd_si * spouse_percentage / 100), spouse_max)
        else:  # Dependent Child
            calculated_si = min(ppd_si * 0.25, 25_00_000)  # 25% of Self PPD SI, max 25 lac
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 25_00_00_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_ttd_linked_si(self, member_type: str, ad_si: float, annual_income: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Temporary Total Disability Linked to Income Sum Insured"""
        if annual_income is None:
            return {
                'error': 'Annual income required for TTD Linked calculation',
                'calculated_si': 0,
                'si_range_from': 0,
                'si_range_to': 2_00_000
            }
        
        # Weekly Sum Insured calculation
        if annual_income <= 50_00_000:  # 50 lacs
            weekly_si = annual_income / 52
        else:
            max_weekly_payment = self._get_coverage_master_value('TTD_LINKED', 'max_weekly_payment', annual_income / 52)
            weekly_si = min(max_weekly_payment, annual_income / 52)
        
        # Total Sum Insured
        max_weeks = self._get_coverage_master_value('TTD_LINKED', 'max_weeks', 104)  # 2 years
        total_si = weekly_si * max_weeks
        
        if member_type in ['Spouse', 'Dependent_Child']:
            max_spouse_child = self._get_coverage_master_value('TTD_LINKED', 'spouse_child_max', total_si * 0.25)
            calculated_si = min(total_si * 0.25, max_spouse_child)
        else:
            calculated_si = total_si
        
        return {
            'calculated_si': calculated_si,
            'weekly_si': weekly_si,
            'si_range_from': 0,
            'si_range_to': 2_00_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_ttd_non_linked_si(self, member_type: str, ad_si: float, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Temporary Total Disability Non-Linked to Income Sum Insured"""
        # 1% of AD SI with limiter from coverage master
        base_si = ad_si * 0.01
        max_weekly_payout = self._get_coverage_master_value('TTD_NON_LINKED', 'max_weekly_payout', 300_000)
        
        if member_type == 'Self':
            calculated_si = min(base_si, max_weekly_payout)
        elif member_type == 'Spouse':
            spouse_limit = self._get_coverage_master_value('TTD_NON_LINKED', 'spouse_limit', base_si)
            calculated_si = min(base_si, spouse_limit)
        else:  # Dependent Child - NA
            calculated_si = 0
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 300_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_outpatient_si(self, member_type: str, ad_si: float, user_selected_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Out-patient Accidental Expenses Sum Insured"""
        if user_selected_si is None:
            user_selected_si = 50_000  # Default
        
        # Validate user selection is within range
        calculated_si = max(10_000, min(user_selected_si, 1_00_000))
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 10_000,
            'si_range_to': 1_00_000,
            'rate_type': 'Absolute SI'
        }

    def _calculate_inpatient_si(self, member_type: str, ad_si: float, user_selected_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate In-patient Accidental Hospitalization Expenses Sum Insured"""
        if user_selected_si is None:
            user_selected_si = 5_00_000  # Default
        
        # Validate user selection is within range
        calculated_si = max(1_00_000, min(user_selected_si, 10_00_000))
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 1_00_000,
            'si_range_to': 10_00_000,
            'rate_type': 'Absolute SI'
        }

    def _calculate_coma_benefit_si(self, member_type: str, ad_si: float, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Coma Benefit Sum Insured"""
        # 10% of AD SI, max 10 lacs
        calculated_si = min(ad_si * 0.10, 10_00_000)
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 10_00_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_child_education_si(self, member_type: str, ad_si: float, ptd_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Child Education Benefit Sum Insured"""
        # 5% of AD or PTD SI, max 5 lacs
        base_si = max(ad_si, ptd_si or 0)
        calculated_si = min(base_si * 0.05, 5_00_000)
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 5_00_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_loan_shield_si(self, member_type: str, ad_si: float, loan_amount: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Loan Shield Sum Insured"""
        if loan_amount is None:
            loan_amount = 0
        
        # Min(Min(100% of AD SI, Loan Amount), max SI allowed by coverage master)
        max_allowed = self._get_coverage_master_value('LOAN_SHIELD', 'max_si', 6_25_00_000)
        calculated_si = min(min(ad_si, loan_amount), max_allowed)
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 6_25_00_000,
            'rate_type': 'Per Lakh'
        }
    def _calculate_emergency_road_ambulance_si(self, member_type: str, ad_si: float, user_selected_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Emergency Road Ambulance Sum Insured"""
        if user_selected_si is None:
            user_selected_si = 15_000  # Default
        
        calculated_si = max(5_000, min(user_selected_si, 25_000))
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 5_000,
            'si_range_to': 25_000,
            'rate_type': 'Absolute SI'
        }

    def _calculate_emergency_air_ambulance_si(self, member_type: str, ad_si: float, user_selected_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Emergency Air Ambulance Sum Insured"""
        if user_selected_si is None:
            user_selected_si = 15_00_000  # Default
        
        calculated_si = max(5_00_000, min(user_selected_si, 25_00_000))
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 5_00_000,
            'si_range_to': 25_00_000,
            'rate_type': 'Absolute SI'
        }

    def _calculate_external_prosthetics_si(self, member_type: str, ad_si: float, ptd_si: float = None, ppd_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Cost of External Prosthetics Sum Insured"""
        # Min(10% of AD/PTD/PPD SI or 100000)
        max_si = max(ad_si, ptd_si or 0, ppd_si or 0)
        calculated_si = min(max_si * 0.10, 1_00_000)
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 1_00_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_fractures_si(self, member_type: str, ad_si: float, user_selected_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Fractures Sum Insured"""
        if user_selected_si is None or user_selected_si not in self.USER_SELECTABLE_OPTIONS['fractures']:
            user_selected_si = 50_000  # Default
        
        return {
            'calculated_si': user_selected_si,
            'si_range_from': 50_000,
            'si_range_to': 10_00_000,
            'rate_type': 'Per Lakh',
            'selectable_options': self.USER_SELECTABLE_OPTIONS['fractures']
        }

    def _calculate_burns_si(self, member_type: str, ad_si: float, user_selected_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Burns Sum Insured"""
        if user_selected_si is None or user_selected_si not in self.USER_SELECTABLE_OPTIONS['burns']:
            user_selected_si = 50_000  # Default
        
        return {
            'calculated_si': user_selected_si,
            'si_range_from': 50_000,
            'si_range_to': 10_00_000,
            'rate_type': 'Per Lakh',
            'selectable_options': self.USER_SELECTABLE_OPTIONS['burns']
        }

    def _calculate_family_transportation_si(self, member_type: str, ad_si: float, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Family Transportation Sum Insured"""
        # Only one value - 50000
        calculated_si = 50_000
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 50_000,
            'si_range_to': 50_000,
            'rate_type': 'Absolute SI'
        }

    def _calculate_repatriation_si(self, member_type: str, ad_si: float, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Repatriation of Mortal Remains Sum Insured"""
        # Min(1% of AD SI, 1L)
        calculated_si = min(ad_si * 0.01, 1_00_000)
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 1_00_000,
            'rate_type': 'Per Mile'
        }

    def _calculate_home_alteration_si(self, member_type: str, ad_si: float, ptd_si: float = None, ppd_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Home Alteration and Vehicle Modification Sum Insured"""
        # Min(25% of PTD/PPD, 500000)
        max_si = max(ptd_si or 0, ppd_si or 0)
        calculated_si = min(max_si * 0.25, 5_00_000)
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 5_00_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_premium_benefit_si(self, member_type: str, ad_si: float, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Premium Benefit Sum Insured"""
        # 3 consecutive year premiums, max 40000
        calculated_si = min(40_000, 40_000)  # Fixed at max
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 40_000,
            'rate_type': 'Absolute'
        }

    def _calculate_special_child_care_si(self, member_type: str, ad_si: float, ptd_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Special Child Care Benefit Sum Insured"""
        # Min(1% of AD/PTD SI, 500000)
        max_si = max(ad_si, ptd_si or 0)
        calculated_si = min(max_si * 0.01, 5_00_000)
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 5_00_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_surviving_child_si(self, member_type: str, ad_si: float, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Surviving Child Benefit Sum Insured"""
        # Min(20% of AD SI, 2000000)
        calculated_si = min(ad_si * 0.20, 20_00_000)
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 20_00_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_physiotherapy_si(self, member_type: str, ad_si: float, sessions: int = 15, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Physiotherapy Benefit Sum Insured"""
        # Number of sessions * 1000. Max 15 sessions allowed
        sessions = min(sessions, 15)
        calculated_si = sessions * 1_000
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 15_000,
            'rate_type': 'Absolute',
            'sessions': sessions
        }

    def _calculate_funeral_si(self, member_type: str, ad_si: float, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Funeral Benefit Sum Insured"""
        # Min(1% of AD SI, 25000)
        calculated_si = min(ad_si * 0.01, 25_000)
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 25_000,
            'rate_type': 'Per Mile'
        }

    def _calculate_bereavement_counselling_si(self, member_type: str, ad_si: float, sessions: int = 3, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Bereavement and Trauma Counselling Benefit Sum Insured"""
        # Number of sessions * 3000. Max 3 sessions allowed
        sessions = min(sessions, 3)
        calculated_si = sessions * 3_000
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 9_000,
            'rate_type': 'Absolute',
            'sessions': sessions
        }

    def _calculate_marriage_expenses_si(self, member_type: str, ad_si: float, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Marriage Expenses for Children Sum Insured"""
        # Min(20% of AD SI, 1000000)
        calculated_si = min(ad_si * 0.20, 10_00_000)
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 10_00_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_public_carrier_si(self, member_type: str, ad_si: float, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Public (Common Carrier Benefit) Sum Insured"""
        # 100% of AD SI
        calculated_si = ad_si
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 25_00_00_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_adventure_sports_si(self, member_type: str, ad_si: float, ptd_si: float = None, ppd_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Adventure Sports Sum Insured"""
        # 100% of AD / PTD / PPD
        max_si = max(ad_si, ptd_si or 0, ppd_si or 0)
        calculated_si = max_si
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 25_00_00_000,
            'rate_type': 'Absolute'
        }

    def _calculate_parental_care_si(self, member_type: str, ad_si: float, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Parental Care Sum Insured"""
        # Min(10% of AD SI, 500000)
        calculated_si = min(ad_si * 0.10, 5_00_000)
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 5_00_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_pet_care_si(self, member_type: str, ad_si: float, user_selected_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Pet Care Sum Insured"""
        if user_selected_si is None or user_selected_si not in self.USER_SELECTABLE_OPTIONS['pet_care']:
            user_selected_si = 1_000  # Default
        
        return {
            'calculated_si': user_selected_si,
            'si_range_from': 1_000,
            'si_range_to': 2_000,
            'rate_type': 'Absolute and Per lakh',
            'selectable_options': self.USER_SELECTABLE_OPTIONS['pet_care']
        }

    def _calculate_prolonged_hospitalization_si(self, member_type: str, ad_si: float, ptd_si: float = None, ppd_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Prolonged Hospitalization Benefit Sum Insured"""
        # Min(1% of AD/PTD/PPD SI, 50000)
        max_si = max(ad_si, ptd_si or 0, ppd_si or 0)
        calculated_si = min(max_si * 0.01, 50_000)
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 50_000,
            'rate_type': 'Per Mile'
        }

    def _calculate_restore_benefit_si(self, member_type: str, ad_si: float, inpatient_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Restore Benefit Sum Insured"""
        # 100% of In-patient accidental hospitalization expenses
        if inpatient_si is None:
            inpatient_si = 5_00_000  # Default inpatient SI
        
        calculated_si = inpatient_si
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 1_00_000,
            'si_range_to': 10_00_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_daily_cash_si(self, member_type: str, ad_si: float, user_selected_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Accidental Hospitalization Daily Cash Sum Insured"""
        if user_selected_si is None or user_selected_si not in self.USER_SELECTABLE_OPTIONS['daily_cash']:
            user_selected_si = 1_000  # Default
        
        return {
            'calculated_si': user_selected_si,
            'si_range_from': 1_000,
            'si_range_to': 3_000,
            'rate_type': 'Absolute',
            'selectable_options': self.USER_SELECTABLE_OPTIONS['daily_cash']
        }

    def _calculate_emi_protect_si(self, member_type: str, ad_si: float, emi_amount: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate EMI Protect Sum Insured"""
        # Min(5% of AD SI, 500000, EMI of 3 months)
        base_si = ad_si * 0.05
        emi_3_months = (emi_amount or 0) * 3
        calculated_si = min(base_si, 5_00_000, emi_3_months if emi_3_months > 0 else 5_00_000)
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 0,
            'si_range_to': 5_00_000,
            'rate_type': 'Per Lakh'
        }

    def _calculate_transportation_medicines_si(self, member_type: str, ad_si: float, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Transportation of Imported Medicines Sum Insured"""
        # Max 20000
        calculated_si = 20_000
        
        return {
            'calculated_si': calculated_si,
            'si_range_from': 20_000,
            'si_range_to': 20_000,
            'rate_type': 'Absolute'
        }

    def _calculate_trip_cancellation_si(self, member_type: str, ad_si: float, user_selected_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Trip Cancellation Sum Insured"""
        if user_selected_si is None or user_selected_si not in self.USER_SELECTABLE_OPTIONS['trip_cancellation']:
            user_selected_si = 3_000  # Default
        
        return {
            'calculated_si': user_selected_si,
            'si_range_from': 3_000,
            'si_range_to': 5_000,
            'rate_type': 'Absolute',
            'selectable_options': self.USER_SELECTABLE_OPTIONS['trip_cancellation']
        }

    def _calculate_trip_interruption_si(self, member_type: str, ad_si: float, user_selected_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Trip Interruption Sum Insured"""
        if user_selected_si is None or user_selected_si not in self.USER_SELECTABLE_OPTIONS['trip_interruption']:
            user_selected_si = 3_000  # Default
        
        return {
            'calculated_si': user_selected_si,
            'si_range_from': 3_000,
            'si_range_to': 5_000,
            'rate_type': 'Absolute',
            'selectable_options': self.USER_SELECTABLE_OPTIONS['trip_interruption']
        }

    def _calculate_missed_connection_si(self, member_type: str, ad_si: float, user_selected_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Missed Connection Sum Insured"""
        if user_selected_si is None or user_selected_si not in self.USER_SELECTABLE_OPTIONS['missed_connection']:
            user_selected_si = 1_000  # Default
        
        return {
            'calculated_si': user_selected_si,
            'si_range_from': 1_000,
            'si_range_to': 3_000,
            'rate_type': 'Absolute',
            'selectable_options': self.USER_SELECTABLE_OPTIONS['missed_connection']
        }

    def _calculate_accommodation_extension_si(self, member_type: str, ad_si: float, user_selected_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Accommodation Extension Sum Insured"""
        if user_selected_si is None or user_selected_si not in self.USER_SELECTABLE_OPTIONS['accommodation_extension']:
            user_selected_si = 3_000  # Default
        
        return {
            'calculated_si': user_selected_si,
            'si_range_from': 3_000,
            'si_range_to': 5_000,
            'rate_type': 'Absolute',
            'selectable_options': self.USER_SELECTABLE_OPTIONS['accommodation_extension']
        }

    def _calculate_global_treatment_si(self, member_type: str, ad_si: float, user_selected_si: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Global Treatment for Inpatient Accident Hospitalization Sum Insured"""
        if user_selected_si is None or user_selected_si not in self.USER_SELECTABLE_OPTIONS['global_treatment']:
            user_selected_si = 5_00_000  # Default
        
        return {
            'calculated_si': user_selected_si,
            'si_range_from': 5_00_000,
            'si_range_to': 50_00_000,
            'rate_type': 'Absolute',
            'selectable_options': self.USER_SELECTABLE_OPTIONS['global_treatment']
        }

    def _calculate_personal_effects_si(self, member_type: str, ad_si: float, user_selected_si: float = None, deductible: float = None, *args, **kwargs) -> Dict[str, Any]:
        """Calculate Personal Effects Cover Sum Insured"""
        if user_selected_si is None or user_selected_si not in self.USER_SELECTABLE_OPTIONS['personal_effects']:
            user_selected_si = 50_000  # Default
        
        if deductible is None:
            deductible = 5_000 if user_selected_si == 50_000 else 10_000
        
        return {
            'calculated_si': user_selected_si,
            'deductible': deductible,
            'si_range_from': 50_000,
            'si_range_to': 1_00_000,
            'rate_type': 'Absolute',
            'selectable_options': self.USER_SELECTABLE_OPTIONS['personal_effects']
        }

    def calculate_all_coverages(self, 
                              member_type: str,
                              ad_si: float,
                              ptd_si: Optional[float] = None,
                              ppd_si: Optional[float] = None,
                              annual_income: Optional[float] = None,
                              loan_amount: Optional[float] = None,
                              user_selections: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Calculate all coverage types for a member
        
        Args:
            member_type: 'Self', 'Spouse', 'Dependent_Child'
            ad_si: Accidental Death Sum Insured
            ptd_si: Permanent Total Disability Sum Insured
            ppd_si: Permanent Partial Disability Sum Insured
            annual_income: Annual income for TTD calculations
            loan_amount: Loan amount for loan shield
            user_selections: Dictionary of user-selected SIs for various coverages
            
        Returns:
            Dictionary with all calculated coverages
        """
        if user_selections is None:
            user_selections = {}
        
        # List of all coverage types
        coverage_types = [
            'AD', 'PTD', 'PPD', 'TTD_LINKED', 'TTD_NON_LINKED',
            'OUT_PATIENT', 'IN_PATIENT', 'COMA_BENEFIT', 'CHILD_EDUCATION',
            'LOAN_SHIELD', 'EMERGENCY_ROAD_AMBULANCE', 'EMERGENCY_AIR_AMBULANCE',
            'EXTERNAL_PROSTHETICS', 'FRACTURES', 'BURNS', 'FAMILY_TRANSPORTATION',
            'REPATRIATION', 'HOME_ALTERATION', 'PREMIUM_BENEFIT', 'SPECIAL_CHILD_CARE',
            'SURVIVING_CHILD', 'PHYSIOTHERAPY', 'FUNERAL', 'BEREAVEMENT_COUNSELLING',
            'MARRIAGE_EXPENSES', 'PUBLIC_CARRIER', 'ADVENTURE_SPORTS', 'PARENTAL_CARE',
            'PET_CARE', 'PROLONGED_HOSPITALIZATION', 'RESTORE_BENEFIT', 'DAILY_CASH',
            'EMI_PROTECT', 'TRANSPORTATION_MEDICINES', 'TRIP_CANCELLATION',
            'TRIP_INTERRUPTION', 'MISSED_CONNECTION', 'ACCOMMODATION_EXTENSION',
            'GLOBAL_TREATMENT', 'PERSONAL_EFFECTS'
        ]
        
        results = {}
        
        for coverage_type in coverage_types:
            try:
                result = self.calculate_coverage_si(
                    coverage_type=coverage_type,
                    member_type=member_type,
                    ad_si=ad_si,
                    ptd_si=ptd_si,
                    ppd_si=ppd_si,
                    annual_income=annual_income,
                    loan_amount=loan_amount,
                    user_selected_si=user_selections.get(coverage_type.lower()),
                    **user_selections
                )
                results[coverage_type] = result
            except Exception as e:
                results[coverage_type] = {
                    'error': str(e),
                    'calculated_si': 0,
                    'si_range_from': 0,
                    'si_range_to': 0
                }
        
        return {
            'member_type': member_type,
            'base_si': {
                'ad_si': ad_si,
                'ptd_si': ptd_si,
                'ppd_si': ppd_si
            },
            'coverages': results,
            'calculation_timestamp': __import__('datetime').datetime.now().isoformat()
        }


# Utility functions for easy usage
def calculate_member_coverage(member_type: str, 
                            ad_si: float,
                            coverage_master_data: Optional[Dict] = None,
                            **kwargs) -> Dict[str, Any]:
    """
    Convenience function to calculate coverage for a single member
    
    Args:
        member_type: 'Self', 'Spouse', 'Dependent_Child'
        ad_si: Accidental Death Sum Insured
        coverage_master_data: Coverage master rules data
        **kwargs: Additional parameters (ptd_si, ppd_si, annual_income, etc.)
        
    Returns:
        Dictionary with all calculated coverages
    """
    calculator = CoverageCalculator(coverage_master_data)
    return calculator.calculate_all_coverages(member_type, ad_si, **kwargs)


def calculate_family_coverage(family_members: List[Dict[str, Any]], 
                            coverage_master_data: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Calculate coverage for all family members
    
    Args:
        family_members: List of member dictionaries with keys:
                       - member_type: 'Self', 'Spouse', 'Dependent_Child'
                       - ad_si: Accidental Death Sum Insured
                       - Other optional parameters
        coverage_master_data: Coverage master rules data
        
    Returns:
        Dictionary with coverage calculations for all members
    """
    calculator = CoverageCalculator(coverage_master_data)
    results = {}
    
    for i, member in enumerate(family_members):
        member_type = member.get('member_type', f'Member_{i+1}')
        ad_si = member.get('ad_si', 0)
        
        # Extract other parameters
        member_params = {k: v for k, v in member.items() 
                        if k not in ['member_type', 'ad_si']}
        
        results[member_type] = calculator.calculate_all_coverages(
            member_type, ad_si, **member_params
        )
    
    return {
        'family_coverage': results,
        'calculation_timestamp': __import__('datetime').datetime.now().isoformat()
    }


if __name__ == "__main__":
    # Example usage
    print("Coverage Calculator - Example Usage")
    print("=" * 50)
    
    # Example 1: Single member calculation
    member_coverage = calculate_member_coverage(
        member_type='Self',
        ad_si=25_00_000,  # 25 lacs
        ptd_si=25_00_000,
        ppd_si=25_00_000,
        annual_income=12_00_000,  # 12 lacs
        loan_amount=50_00_000,    # 50 lacs
        user_selections={
            'fractures': 2_50_000,
            'burns': 2_50_000,
            'daily_cash': 1_500
        }
    )
    
    print(f"Self Coverage Calculation:")
    print(f"AD SI: ₹{member_coverage['coverages']['AD']['calculated_si']:,}")
    print(f"PTD SI: ₹{member_coverage['coverages']['PTD']['calculated_si']:,}")
    print(f"Coma Benefit: ₹{member_coverage['coverages']['COMA_BENEFIT']['calculated_si']:,}")
    print()
    
    # Example 2: Family coverage calculation
    family_members = [
        {
            'member_type': 'Self',
            'ad_si': 50_00_000,
            'annual_income': 15_00_000,
            'user_selections': {'fractures': 5_00_000}
        },
        {
            'member_type': 'Spouse',
            'ad_si': 25_00_000,
            'user_selections': {'burns': 2_50_000}
        },
        {
            'member_type': 'Dependent_Child',
            'ad_si': 10_00_000
        }
    ]
    
    family_coverage = calculate_family_coverage(family_members)
    
    print("Family Coverage Summary:")
    for member_type, coverage in family_coverage['family_coverage'].items():
        ad_si = coverage['coverages']['AD']['calculated_si']
        coma_si = coverage['coverages']['COMA_BENEFIT']['calculated_si']
        print(f"{member_type}: AD=₹{ad_si:,}, Coma=₹{coma_si:,}")