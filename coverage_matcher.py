#!/usr/bin/env python3
"""
Coverage Matcher for TATA AIG API
Matches payload criteria with ASGP Coverage Master to determine Mandatory and Optional coverages
Supports multiple matching rules with Rule Score prioritization
"""

import pandas as pd
from datetime import datetime, date
from dateutil.relativedelta import relativedelta

class CoverageMatcher:
    def __init__(self, excel_path="/Users/nbhagat3/python /ASGP_Coverage_Master_Day1_Sample_Draft_test_V4.xlsx"):
        """Initialize the coverage matcher with Excel data"""
        self.excel_path = excel_path
        self.rules_df = None
        self.cover_codes_df = None
        self.age_slabs_df = None
        self.tenure_slabs_df = None
        self.load_data()
    
    def load_data(self):
        """Load all required data from Excel"""
        try:
            print("📊 Loading ASGP Coverage Master data...")
            
            # Load Applicability Rules
            self.rules_df = pd.read_excel(self.excel_path, sheet_name='Applicability_Rules')
            print(f"   ✅ Loaded {len(self.rules_df)} applicability rules")
            
            # Load Cover Codes
            self.cover_codes_df = pd.read_excel(self.excel_path, sheet_name='Cover Codes')
            print(f"   ✅ Loaded {len(self.cover_codes_df)} cover codes")
            
            # Load Age Slabs
            self.age_slabs_df = pd.read_excel(self.excel_path, sheet_name='Age Slab')
            print(f"   ✅ Loaded {len(self.age_slabs_df)} age slabs")
            
            # Load Tenure Slabs
            self.tenure_slabs_df = pd.read_excel(self.excel_path, sheet_name='Tenure Slab')
            print(f"   ✅ Loaded {len(self.tenure_slabs_df)} tenure slabs")
            
            # Create cover code lookup
            self.cover_lookup = {}
            for _, row in self.cover_codes_df.iterrows():
                code = row['Cover Code']
                self.cover_lookup[code] = {
                    'name': row['Cover Name'],
                    'base_eligibility': row['Eligibility Base Covers'],
                    'optional_eligibility': row['Eligibility Optional Covers']
                }
            
        except Exception as e:
            print(f"❌ Error loading data: {str(e)}")
            raise
    
    def normalize_relationship(self, relationship):
        """Normalize relationship names to match Excel Member_Type values
        
        Maps:
        - Son, Son1, Son2, Son3, etc. -> Child
        - Daughter, Daughter1, Daughter2, etc. -> Child
        - Self -> Self
        - Spouse -> Spouse
        - Father, Mother, Father-in-law, Mother-in-law -> Parent (if needed)
        """
        if not relationship:
            return relationship
        
        rel_lower = relationship.lower()
        
        # Map child relationships
        if rel_lower.startswith('son') or rel_lower.startswith('daughter') or rel_lower == 'child':
            return 'Child'
        
        # Map parent relationships (if needed in future)
        if rel_lower in ['father', 'mother', 'father-in-law', 'mother-in-law']:
            return 'Parent'
        
        # Keep Self and Spouse as-is (capitalize first letter)
        return relationship.capitalize()
    
    def calculate_age(self, dob_str):
        """Calculate age from DOB string (DD/MM/YYYY format)"""
        try:
            dob = datetime.strptime(dob_str, "%d/%m/%Y")
            today = date.today()
            age = relativedelta(today, dob.date()).years
            return age
        except Exception as e:
            print(f"   ⚠️ Error calculating age from '{dob_str}': {e}")
            return None
    
    def calculate_age_from_dob(self, dob_str):
        """Calculate age from DOB - alias for calculate_age"""
        return self.calculate_age(dob_str)
    
    def extract_criteria_from_payload(self, payload, member_agp_map, state=None):
        """Extract matching criteria from payload with member-specific AGP"""
        
        criteria = {
            'channel': payload.get('producerType', ''),
            'business_type': payload.get('businessType', ''),
            'tenure': payload.get('tenure', 1),
            'member_agp_map': member_agp_map,  # Store member-specific AGP map
            'state': state or '',
        }
        
        # Extract member details with calculated age from DOB and their specific AGP
        members = []
        for member in payload.get('memberDetails', []):
            dob = member.get('dob', '')
            relationship = member.get('relationship', '')
            
            # Calculate age from DOB
            age = self.calculate_age(dob) if dob else None
            
            # Get member-specific AGP
            member_agp = member_agp_map.get(relationship, 'A')
            
            member_info = {
                'relationship': relationship,
                'dob': dob,
                'age': age,
                'gender': member.get('gender', ''),
                'occupation': member.get('occupation', ''),
                'employment_type': member.get('employmentType', ''),
                'annual_income': member.get('annualIncome', 0),
                'agp_classification': member_agp  # Add member-specific AGP
            }
            members.append(member_info)
            
            # Print age calculation for visibility
            if age is not None:
                print(f"   📅 {member_info['relationship']}: DOB {dob} → Age {age} years, AGP: {member_agp}")
        
        criteria['members'] = members
        
        # Proposer info
        proposer = payload.get('proposer', {})
        criteria['proposer'] = {
            'occupation': proposer.get('occupation', ''),
            'annual_income': proposer.get('annualIncome', 0),
            'pincode': proposer.get('address', {}).get('pincode', '')
        }
        
        return criteria
    
    def check_rule_match(self, rule, criteria):
        """Check if a rule matches the criteria and return match details"""
        
        matches = {}
        is_match = True
        
        # Match State
        rule_state = str(rule.get('State', '')).strip()
        if rule_state and rule_state.lower() != 'nan':
            if criteria['state'] and rule_state.lower() == criteria['state'].lower():
                matches['state'] = {'matched': True, 'expected': rule_state, 'actual': criteria['state']}
            else:
                matches['state'] = {'matched': False, 'expected': rule_state, 'actual': criteria['state']}
                is_match = False
        else:
            matches['state'] = {'matched': True, 'expected': 'Any', 'actual': criteria['state']}
        
        # Match channel - also include blank/empty channel values
        rule_channel = str(rule.get('channel', '')).strip()
        if rule_channel and rule_channel.lower() != 'nan':
            # Rule has a specific channel - match if criteria channel matches OR rule channel is blank
            if criteria['channel'] and rule_channel.lower() == criteria['channel'].lower():
                matches['channel'] = {'matched': True, 'expected': rule_channel, 'actual': criteria['channel']}
            else:
                matches['channel'] = {'matched': False, 'expected': rule_channel, 'actual': criteria['channel']}
                is_match = False
        else:
            # Rule has blank/empty channel - always matches (applies to all channels)
            matches['channel'] = {'matched': True, 'expected': 'Any/Blank', 'actual': criteria['channel']}
        
        # Match business type
        rule_business = str(rule.get('business_type', '')).strip()
        if rule_business and rule_business.lower() != 'nan':
            if criteria['business_type'] and rule_business.lower() == criteria['business_type'].lower():
                matches['business_type'] = {'matched': True, 'expected': rule_business, 'actual': criteria['business_type']}
            else:
                matches['business_type'] = {'matched': False, 'expected': rule_business, 'actual': criteria['business_type']}
                is_match = False
        else:
            matches['business_type'] = {'matched': True, 'expected': 'Any', 'actual': criteria['business_type']}
        
        # Match tenure
        tenure_from = rule.get('policy_tenure_from', 0)
        tenure_to = rule.get('policy_tenure_to', 99)
        if pd.notna(tenure_from) and pd.notna(tenure_to):
            if tenure_from <= criteria['tenure'] <= tenure_to:
                matches['tenure'] = {'matched': True, 'expected': f"{tenure_from}-{tenure_to}", 'actual': criteria['tenure']}
            else:
                matches['tenure'] = {'matched': False, 'expected': f"{tenure_from}-{tenure_to}", 'actual': criteria['tenure']}
                is_match = False
        else:
            matches['tenure'] = {'matched': True, 'expected': 'Any', 'actual': criteria['tenure']}
        
        # Match risk class (AGP) - Member-specific matching
        rule_risk_class = str(rule.get('risk_class', '')).strip()
        rule_member_type = str(rule.get('Member_Type', '')).strip()
        rule_member_type_lower = rule_member_type.lower() if rule_member_type and rule_member_type.lower() != 'nan' else ''
        
        # Find the target member for this rule (based on Member_Type)
        # Use normalized relationship for matching
        target_member = None
        if rule_member_type_lower:
            for member in criteria['members']:
                normalized_rel = self.normalize_relationship(member['relationship'])
                if normalized_rel.lower() == rule_member_type_lower:
                    target_member = member
                    break
        
        # Match AGP for the specific member
        if rule_risk_class and rule_risk_class.lower() != 'nan':
            if target_member:
                # Check AGP for the specific member
                member_agp = target_member.get('agp_classification', 'A')
                if rule_risk_class.upper() == member_agp.upper():
                    matches['risk_class'] = {'matched': True, 'expected': rule_risk_class, 'actual': member_agp, 'member': target_member['relationship']}
                else:
                    matches['risk_class'] = {'matched': False, 'expected': rule_risk_class, 'actual': member_agp, 'member': target_member['relationship']}
                    is_match = False
            else:
                # No specific member type in rule, check if any member matches
                any_member_matches = False
                member_agps = []
                for member in criteria['members']:
                    member_agp = member.get('agp_classification', 'A')
                    member_agps.append(f"{member['relationship']}:{member_agp}")
                    if rule_risk_class.upper() == member_agp.upper():
                        any_member_matches = True
                        break
                
                if any_member_matches:
                    matches['risk_class'] = {'matched': True, 'expected': rule_risk_class, 'actual': member_agps}
                else:
                    matches['risk_class'] = {'matched': False, 'expected': rule_risk_class, 'actual': member_agps}
                    is_match = False
        else:
            # Rule doesn't specify AGP
            member_agps = [f"{m['relationship']}:{m.get('agp_classification', 'A')}" for m in criteria['members']]
            matches['risk_class'] = {'matched': True, 'expected': 'Any', 'actual': member_agps}
        
        # Match member type
        if rule_member_type_lower:
            member_type_matched = target_member is not None
            matches['member_type'] = {
                'matched': member_type_matched, 
                'expected': rule_member_type, 
                'actual': [m['relationship'] for m in criteria['members']]
            }
            if not member_type_matched:
                is_match = False
        else:
            matches['member_type'] = {'matched': True, 'expected': 'Any', 'actual': [m['relationship'] for m in criteria['members']]}
        
        # Match age range - for the SPECIFIC member type
        age_from = rule.get('age_from', 0)
        age_to = rule.get('age_to', 100)
        age_matched = True
        actual_age = None
        
        if pd.notna(age_from) and pd.notna(age_to):
            if target_member and target_member['age'] is not None:
                # Check age for the specific member type
                actual_age = target_member['age']
                if not (age_from <= actual_age <= age_to):
                    age_matched = False
            elif not rule_member_type_lower:
                # If no specific member type, check all members
                for member in criteria['members']:
                    if member['age'] is not None:
                        if not (age_from <= member['age'] <= age_to):
                            age_matched = False
                            break
                actual_age = [m['age'] for m in criteria['members']]
        
        matches['age_range'] = {
            'matched': age_matched, 
            'expected': f"{age_from}-{age_to}", 
            'actual': actual_age if actual_age is not None else [m['age'] for m in criteria['members']]
        }
        if not age_matched:
            is_match = False
        
        # Match income range - for the SPECIFIC member type
        income_from = rule.get('annual_income_from', 0)
        income_to = rule.get('annual_income_to', float('inf'))
        income_matched = True
        actual_income = None
        
        if pd.notna(income_from) and pd.notna(income_to):
            if target_member:
                # Check income for the specific member type
                actual_income = target_member['annual_income']
                if not (income_from <= actual_income <= income_to):
                    income_matched = False
            elif not rule_member_type_lower:
                # If no specific member type, check all members
                for member in criteria['members']:
                    if not (income_from <= member['annual_income'] <= income_to):
                        income_matched = False
                        break
                actual_income = [m['annual_income'] for m in criteria['members']]
        
        matches['income_range'] = {
            'matched': income_matched, 
            'expected': f"{income_from}-{income_to}", 
            'actual': actual_income if actual_income is not None else [m['annual_income'] for m in criteria['members']]
        }
        if not income_matched:
            is_match = False
        
        # Match occupation type (Salaried/Self employed) - for the SPECIFIC member type
        rule_occupation = str(rule.get('insured_occupation', '')).strip()
        
        if rule_occupation and rule_occupation.lower() != 'nan':
            occupation_matched = False
            matched_member_employment = None
            
            if target_member:
                # Check occupation for the specific member type
                member_emp = target_member['employment_type'].lower() if target_member['employment_type'] else ''
                if member_emp == rule_occupation.lower():
                    occupation_matched = True
                    matched_member_employment = target_member['employment_type']
            elif not rule_member_type_lower:
                # If no specific member type, check any member
                for member in criteria['members']:
                    member_emp = member['employment_type'].lower() if member['employment_type'] else ''
                    if member_emp == rule_occupation.lower():
                        occupation_matched = True
                        matched_member_employment = member['employment_type']
                        break
            
            matches['occupation_type'] = {
                'matched': occupation_matched, 
                'expected': rule_occupation, 
                'actual': target_member['employment_type'] if target_member else [m['employment_type'] for m in criteria['members']],
                'matched_value': matched_member_employment
            }
            if not occupation_matched:
                is_match = False
        else:
            matches['occupation_type'] = {
                'matched': True, 
                'expected': 'Any', 
                'actual': [m['employment_type'] for m in criteria['members']]
            }
        
        return is_match, matches
    
    def find_all_matching_rules(self, criteria):
        """Find all rules that match the criteria"""
        
        matching_rules = []
        
        for _, rule in self.rules_df.iterrows():
            is_match, match_details = self.check_rule_match(rule, criteria)
            
            if is_match:
                rule_score = rule.get('Rule Score', 0)
                if pd.isna(rule_score):
                    rule_score = 0
                
                matching_rules.append({
                    'rule_id': rule.get('rule_id'),
                    'rule_score': float(rule_score),
                    'match_details': match_details,
                    'mandatory_coverage': rule.get('Mandatory coverage', ''),
                    'optional_coverage': rule.get('Optional Coverage', ''),
                    'state': str(rule.get('State', '')).strip(),
                    'channel': str(rule.get('channel', '')).strip(),
                    'business_type': str(rule.get('business_type', '')).strip(),
                    'risk_class': str(rule.get('risk_class', '')).strip(),
                    'member_type': str(rule.get('Member_Type', '')).strip(),
                    'occupation_type': str(rule.get('insured_occupation', '')).strip(),
                    'age_range': f"{rule.get('age_from', 0)}-{rule.get('age_to', 100)}",
                    'income_range': f"{rule.get('annual_income_from', 0)}-{rule.get('annual_income_to', 'inf')}",
                    'tenure_range': f"{rule.get('policy_tenure_from', 0)}-{rule.get('policy_tenure_to', 99)}",
                    'income_multiplier': rule.get('Income Multiplier (Max)', ''),
                    'si_from': rule.get('AD/PTD/PPD SI from', ''),
                    'si_to': rule.get('AD/PTD/PPD SI to', '')
                })
        
        # Sort by Rule Score (highest first)
        matching_rules.sort(key=lambda x: x['rule_score'], reverse=True)
        
        return matching_rules
    
    def get_highest_score_rules(self, matching_rules):
        """Get all rules with the highest Rule Score"""
        
        if not matching_rules:
            return []
        
        # Find the highest score
        highest_score = matching_rules[0]['rule_score']
        
        # Get all rules with the highest score
        highest_rules = [r for r in matching_rules if r['rule_score'] == highest_score]
        
        return highest_rules
    
    def parse_coverage_codes(self, coverage_string):
        """Parse coverage codes from comma-separated string"""
        if pd.isna(coverage_string) or not coverage_string:
            return []
        
        codes = [code.strip() for code in str(coverage_string).split(',')]
        return [code for code in codes if code]
    
    def get_coverage_details(self, coverage_codes):
        """Get detailed coverage information for given codes"""
        
        details = []
        for code in coverage_codes:
            if code in self.cover_lookup:
                details.append({
                    'code': code,
                    'name': self.cover_lookup[code]['name'],
                    'base_eligibility': self.cover_lookup[code]['base_eligibility'],
                    'optional_eligibility': self.cover_lookup[code]['optional_eligibility']
                })
            else:
                details.append({
                    'code': code,
                    'name': f'Unknown ({code})',
                    'base_eligibility': None,
                    'optional_eligibility': None
                })
        
        return details
    
    def match_coverage(self, payload, member_agp_map, state=None):
        """Main method to match coverage based on payload with member-specific AGP"""
        
        print(f"\n🎯 Matching coverage with member-specific AGP: {member_agp_map}")
        if state:
            print(f"   📍 State filter: {state}")
        
        # Extract criteria from payload (this will calculate ages from DOB and assign member-specific AGP)
        criteria = self.extract_criteria_from_payload(payload, member_agp_map, state)
        
        print(f"\n   📋 Matching Criteria:")
        print(f"      State: {criteria['state'] or 'Any'}")
        print(f"      Channel: {criteria['channel']}")
        print(f"      Business Type: {criteria['business_type']}")
        print(f"      Tenure: {criteria['tenure']} years")
        print(f"      Members: {len(criteria['members'])}")
        
        for member in criteria['members']:
            print(f"         - {member['relationship']}: Age {member['age']} (DOB: {member['dob']}), AGP: {member.get('agp_classification', 'A')}, Income ₹{member['annual_income']:,}, {member['employment_type']}")
        
        # Find all matching rules
        all_matching_rules = self.find_all_matching_rules(criteria)
        
        if not all_matching_rules:
            return {
                'success': False,
                'error': 'No matching rule found',
                'criteria': criteria,
                'total_rules_checked': len(self.rules_df),
                'matching_rules_count': 0
            }
        
        # Get ONLY rules with highest Rule Score
        highest_score_rules = self.get_highest_score_rules(all_matching_rules)
        highest_score = highest_score_rules[0]['rule_score']
        
        print(f"\n   📊 Matching Results:")
        print(f"      Total rules checked: {len(self.rules_df)}")
        print(f"      Total matching rules: {len(all_matching_rules)}")
        print(f"      🏆 Highest Rule Score: {highest_score}")
        
        # Show rules count per member type
        rules_per_member = {}
        for rule in all_matching_rules:
            mt = rule['member_type']
            if mt not in rules_per_member:
                rules_per_member[mt] = 0
            rules_per_member[mt] += 1
        
        for mt, count in rules_per_member.items():
            print(f"      📋 {mt} matching rules: {count}")
        
        # Analyze which members have matching rules
        member_coverage_status = {}
        for member in criteria['members']:
            relationship = member['relationship']
            normalized_rel = self.normalize_relationship(relationship)
            
            # Find rules that match this member (using normalized relationship)
            member_rules = [r for r in all_matching_rules if r['member_type'].lower() == normalized_rel.lower()]
            
            if member_rules:
                member_coverage_status[relationship] = {
                    'has_rules': True,
                    'rule_count': len(member_rules),
                    'highest_score': max(r['rule_score'] for r in member_rules),
                    'age': member['age'],
                    'employment_type': member['employment_type']
                }
            else:
                # Find why no rules match for this member
                reasons = []
                if member['age'] is not None:
                    # Check if age is out of range for any rules targeting this member type (using normalized relationship)
                    age_issues = []
                    for _, rule in self.rules_df.iterrows():
                        rule_member_type = str(rule.get('Member_Type', '')).strip().lower()
                        if rule_member_type == normalized_rel.lower():
                            age_from = rule.get('age_from', 0)
                            age_to = rule.get('age_to', 100)
                            if pd.notna(age_from) and pd.notna(age_to):
                                if not (age_from <= member['age'] <= age_to):
                                    age_issues.append(f"{age_from}-{age_to}")
                    if age_issues:
                        reasons.append(f"Age {member['age']} outside allowed ranges (e.g., {age_issues[0]})")
                
                member_coverage_status[relationship] = {
                    'has_rules': False,
                    'rule_count': 0,
                    'age': member['age'],
                    'employment_type': member['employment_type'],
                    'reasons': reasons if reasons else ['No matching rules found for criteria']
                }
                print(f"\n   ⚠️ No matching rules for {relationship} (Age: {member['age']})")
                for reason in member_coverage_status[relationship]['reasons']:
                    print(f"      - {reason}")
        
        # Group rules by member type and get highest score rules for EACH member
        rules_by_member = {}
        for rule in all_matching_rules:
            member_type = rule['member_type']
            if member_type not in rules_by_member:
                rules_by_member[member_type] = []
            rules_by_member[member_type].append(rule)
        
        # Process ALL matching rules (not just highest score)
        processed_rules = []
        overall_highest_score = highest_score
        total_highest_score_rules = 0
        
        # Count highest score rules
        for member_type, member_rules in rules_by_member.items():
            member_rules.sort(key=lambda x: x['rule_score'], reverse=True)
            member_highest_score = member_rules[0]['rule_score']
            member_highest_rules = [r for r in member_rules if r['rule_score'] == member_highest_score]
            total_highest_score_rules += len(member_highest_rules)
        
        # Process ALL rules for each member
        for member_type, member_rules in rules_by_member.items():
            # Sort by score (highest first)
            member_rules.sort(key=lambda x: x['rule_score'], reverse=True)
            
            for rule in member_rules:
                mandatory_codes = self.parse_coverage_codes(rule['mandatory_coverage'])
                optional_codes = self.parse_coverage_codes(rule['optional_coverage'])
                
                processed_rules.append({
                    'rule_id': rule['rule_id'],
                    'rule_score': rule['rule_score'],
                    'match_details': rule['match_details'],
                    'state': rule['state'],
                    'channel': rule['channel'],
                    'business_type': rule['business_type'],
                    'risk_class': rule['risk_class'],
                    'member_type': rule['member_type'],
                    'occupation_type': rule['occupation_type'],
                    'age_range': rule['age_range'],
                    'income_range': rule['income_range'],
                    'tenure_range': rule['tenure_range'],
                    'income_multiplier': rule['income_multiplier'],
                    'si_from': rule['si_from'],
                    'si_to': rule['si_to'],
                    'mandatory_coverage': {
                        'codes': mandatory_codes,
                        'details': self.get_coverage_details(mandatory_codes),
                        'count': len(mandatory_codes)
                    },
                    'optional_coverage': {
                        'codes': optional_codes,
                        'details': self.get_coverage_details(optional_codes),
                        'count': len(optional_codes)
                    }
                })
                
                print(f"\n   ✅ Rule {rule['rule_id']} (Score: {rule['rule_score']})")
                print(f"      Channel: {rule['channel']}, Member: {rule['member_type']}, Occupation: {rule['occupation_type']}")
                print(f"      Age Range: {rule['age_range']}, Income Range: {rule['income_range']}")
                print(f"      Mandatory: {len(mandatory_codes)}, Optional: {len(optional_codes)}")
        
        # Sort processed rules by member type then by score
        processed_rules.sort(key=lambda x: (x['member_type'], -x['rule_score']))
        
        result = {
            'success': True,
            'criteria': criteria,
            'total_rules_checked': len(self.rules_df),
            'total_matching_rules': len(all_matching_rules),
            'highest_rule_score': overall_highest_score,
            'rules_with_highest_score': total_highest_score_rules,
            'matched_rules': processed_rules,  # ALL matching rules
            'member_coverage_status': member_coverage_status,  # Status for each member
            'rules_by_member': {k: len(v) for k, v in rules_by_member.items()}  # Count per member
        }
        
        return result
    
    def extract_addon_covers_from_response(self, api_response):
        """Extract detailed addon covers from API response including premium values"""
        
        addon_covers = {}
        
        if not api_response or not isinstance(api_response, dict):
            return addon_covers
        
        # Navigate through the response structure
        # Structure is: api_response -> data -> data -> quotes
        outer_data = api_response.get('data', {})
        if not isinstance(outer_data, dict):
            return addon_covers
        
        inner_data = outer_data.get('data', {})
        # inner_data can be a list (empty when no products) or dict (with quotes)
        if not isinstance(inner_data, dict):
            return addon_covers
        
        quotes = inner_data.get('quotes', [])
        
        for quote in quotes:
            # Extract from addonCovers
            covers = quote.get('addonCovers', {})
            
            for cover_key, cover_data in covers.items():
                # Extract base code (e.g., PA01_G1 -> PA01)
                base_code = cover_key.split('_')[0] if '_' in cover_key else cover_key
                group = cover_key.split('_')[1] if '_' in cover_key else 'G1'
                
                cover_info = {
                    'full_code': cover_key,
                    'base_code': base_code,
                    'group': group,
                    'name': cover_data.get('name', ''),
                    'is_mandatory': cover_data.get('isMandatory', False),
                    'opted': cover_data.get('opted', False),
                    'base': cover_data.get('base', False),
                    'relationship': cover_data.get('relationship', ''),
                    'value': cover_data.get('value', 0),  # Premium value
                    'sum_insured': cover_data.get('sumInsured', {})
                }
                
                # Store by base code, group by relationship
                if base_code not in addon_covers:
                    addon_covers[base_code] = []
                
                addon_covers[base_code].append(cover_info)
        
        return addon_covers
    
    def compare_with_api_response(self, coverage_result, api_response):
        """Compare expected coverage with API response including premium values"""
        
        # Extract detailed addon covers from API response
        addon_covers = self.extract_addon_covers_from_response(api_response)
        api_coverages = set(addon_covers.keys())
        
        # Build comparison for each matched rule
        comparisons = []
        
        for rule in coverage_result.get('matched_rules', []):
            expected_mandatory = set(rule['mandatory_coverage']['codes'])
            expected_optional = set(rule['optional_coverage']['codes'])
            
            # Build detailed mandatory coverage comparison with premium values
            mandatory_details = []
            for code in expected_mandatory:
                cover_info = {
                    'code': code,
                    'name': self.cover_lookup.get(code, {}).get('name', 'Unknown'),
                    'found_in_response': code in api_coverages,
                    'api_details': addon_covers.get(code, [])
                }
                
                # Calculate total premium for this coverage across all groups
                total_premium = sum(c.get('value', 0) for c in addon_covers.get(code, []))
                cover_info['total_premium'] = total_premium
                
                mandatory_details.append(cover_info)
            
            # Build detailed optional coverage comparison with premium values
            optional_details = []
            for code in expected_optional:
                cover_info = {
                    'code': code,
                    'name': self.cover_lookup.get(code, {}).get('name', 'Unknown'),
                    'found_in_response': code in api_coverages,
                    'api_details': addon_covers.get(code, [])
                }
                
                # Calculate total premium for this coverage across all groups
                total_premium = sum(c.get('value', 0) for c in addon_covers.get(code, []))
                cover_info['total_premium'] = total_premium
                
                optional_details.append(cover_info)
            
            comparison = {
                'rule_id': rule['rule_id'],
                'rule_score': rule['rule_score'],
                'member_type': rule['member_type'],
                'occupation_type': rule['occupation_type'],
                'mandatory': {
                    'expected': list(expected_mandatory),
                    'in_response': list(expected_mandatory.intersection(api_coverages)),
                    'missing': list(expected_mandatory - api_coverages),
                    'count_expected': len(expected_mandatory),
                    'count_found': len(expected_mandatory.intersection(api_coverages)),
                    'match_percentage': round(len(expected_mandatory.intersection(api_coverages)) / len(expected_mandatory) * 100, 2) if expected_mandatory else 100,
                    'details': mandatory_details
                },
                'optional': {
                    'expected': list(expected_optional),
                    'in_response': list(expected_optional.intersection(api_coverages)),
                    'missing': list(expected_optional - api_coverages),
                    'count_expected': len(expected_optional),
                    'count_found': len(expected_optional.intersection(api_coverages)),
                    'match_percentage': round(len(expected_optional.intersection(api_coverages)) / len(expected_optional) * 100, 2) if expected_optional else 100,
                    'details': optional_details
                }
            }
            
            comparisons.append(comparison)
        
        # Build complete addon covers list with all details
        all_addon_covers = []
        for base_code, covers in addon_covers.items():
            for cover in covers:
                all_addon_covers.append({
                    'code': cover['full_code'],
                    'base_code': base_code,
                    'group': cover['group'],
                    'name': cover['name'],
                    'is_mandatory': cover['is_mandatory'],
                    'opted': cover['opted'],
                    'relationship': cover['relationship'],
                    'value': cover['value'],
                    'sum_insured': cover['sum_insured']
                })
        
        result = {
            'api_coverages_found': list(api_coverages),
            'total_api_coverages': len(api_coverages),
            'addon_covers_details': all_addon_covers,
            'rule_comparisons': comparisons
        }
        
        return result


def test_coverage_matcher():
    """Test the coverage matcher"""
    
    matcher = CoverageMatcher()
    
    test_payload = {
        "lob": "PA",
        "source": "TATA-AIG",
        "businessType": "New Business",
        "tenure": 5,
        "producerType": "Agency",
        "proposer": {
            "address": {"pincode": "400042"},
            "occupation": "Accountant",
            "annualIncome": 1000000
        },
        "memberDetails": [
            {
                "dob": "02/01/2007",
                "relationship": "Self",
                "gender": "Male",
                "occupation": "Agricultural Engineer",
                "employmentType": "Salaried",
                "annualIncome": 1000000
            }
        ]
    }
    
    # Member-specific AGP map
    member_agp_map = {"Self": "A"}
    
    result = matcher.match_coverage(test_payload, member_agp_map)
    
    print("\n" + "="*60)
    print("📊 Coverage Match Result")
    print("="*60)
    
    if result['success']:
        print(f"\n📊 Total matching rules: {result['total_matching_rules']}")
        print(f"🏆 Highest Rule Score: {result['highest_rule_score']}")
        print(f"📋 Rules with highest score: {result['rules_with_highest_score']}")
        
        for i, rule in enumerate(result['matched_rules'], 1):
            print(f"\n--- Rule {i}: ID {rule['rule_id']} (Score: {rule['rule_score']}) ---")
            print(f"Channel: {rule['channel']}, Member: {rule['member_type']}")
            
            print(f"\n✅ Mandatory Coverages ({rule['mandatory_coverage']['count']}):")
            for detail in rule['mandatory_coverage']['details']:
                print(f"   {detail['code']}: {detail['name']}")
            
            print(f"\n📋 Optional Coverages ({rule['optional_coverage']['count']}):")
            for detail in rule['optional_coverage']['details']:
                print(f"   {detail['code']}: {detail['name']}")
    else:
        print(f"❌ Error: {result['error']}")

if __name__ == "__main__":
    test_coverage_matcher()