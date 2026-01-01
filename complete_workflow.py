#!/usr/bin/env python3
"""
TATA AIG Complete API Workflow with Coverage Matching
Flow: Token → API → Occupation Mapping → Coverage Matching → Markdown Report
Supports multiple matching rules with Rule Score prioritization
"""

import requests
import json
import os
from datetime import datetime
from occupation_mapper import OccupationMapper
from coverage_matcher import CoverageMatcher

class CompleteWorkflow:
    def __init__(self, state=None):
        """Initialize the complete workflow"""
        self.base_folder = "api_results"
        self.session_folder = None
        self.occupation_mapper = None
        self.coverage_matcher = None
        self.access_token = None
        self.workflow_data = {}
        self.state = state  # Manual state input for coverage matching
        
        os.makedirs(self.base_folder, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_folder = os.path.join(self.base_folder, f"session_{timestamp}")
        os.makedirs(self.session_folder, exist_ok=True)
        
        print(f"📁 Session folder: {self.session_folder}")
    
    def save_json(self, filename, data):
        """Save data to JSON file"""
        filepath = os.path.join(self.session_folder, filename)
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        return filepath
    
    def step1_generate_token(self):
        """Step 1: Generate fresh access token"""
        
        print("\n" + "="*60)
        print("🔑 STEP 1: Generating Access Token")
        print("="*60)
        
        token_url = "https://uatapigw-tataaig.auth.ap-south-1.amazoncognito.com/oauth2/token"
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Cookie': 'XSRF-TOKEN=739edd56-bf4a-4613-a7f7-da526d88be43'
        }
        
        data = {
            'grant_type': 'client_credentials',
            'scope': 'https://uatapigw.tataaig.com/write',
            'client_id': '3blm3ulmrnnuuodvt13ekh69ko',
            'client_secret': '1t0v85ge46qquj16accnpt69dg4tgtvi9io9a7cpqat6ec6d1rgs'
        }
        
        try:
            print("🔄 Requesting token...")
            response = requests.post(token_url, headers=headers, data=data, timeout=30)
            
            self.save_json("01_token_request.json", {
                "timestamp": datetime.now().isoformat(),
                "url": token_url,
                "headers": headers,
                "data": data
            })
            
            if response.status_code == 200:
                token_data = response.json()
                self.access_token = token_data.get('access_token')
                
                self.save_json("01_token_response.json", {
                    "timestamp": datetime.now().isoformat(),
                    "status_code": response.status_code,
                    "data": token_data
                })
                
                self.workflow_data['token'] = {
                    'status': 'success',
                    'expires_in': token_data.get('expires_in')
                }
                
                print(f"✅ Token generated! Expires in: {token_data.get('expires_in')}s")
                return True
            else:
                self.save_json("01_token_error.json", {
                    "timestamp": datetime.now().isoformat(),
                    "status_code": response.status_code,
                    "error": response.text
                })
                print(f"❌ Token failed: {response.status_code}")
                return False
                
        except Exception as e:
            self.save_json("01_token_exception.json", {"error": str(e)})
            print(f"💥 Error: {str(e)}")
            return False
    
    def step2_hit_api(self, payload):
        """Step 2: Hit the main quotation API"""
        
        print("\n" + "="*60)
        print("🚀 STEP 2: Hitting Main API")
        print("="*60)
        
        url = "https://bolt-api-dev.tataaig.com/quotation/pa/create"
        
        headers = {
            'accept': 'application/json, text/plain, */*',
            'content-type': 'application/json',
            'authorization': self.access_token,
            'origin': 'https://dev10bn.tataaig.com'
        }
        
        try:
            self.save_json("02_api_request.json", {
                "timestamp": datetime.now().isoformat(),
                "url": url,
                "headers": headers,
                "payload": payload
            })
            
            print("🔄 Sending request...")
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            
            print(f"📊 Status: {response.status_code}")
            print(f"⚡ Time: {response.elapsed.total_seconds():.2f}s")
            
            response_data = None
            if response.status_code in [200, 201]:
                try:
                    response_data = response.json()
                except:
                    response_data = response.text
                print("✅ API call successful!")
            else:
                print(f"❌ API failed: {response.status_code}")
            
            self.save_json("02_api_response.json", {
                "timestamp": datetime.now().isoformat(),
                "status_code": response.status_code,
                "response_time": response.elapsed.total_seconds(),
                "data": response_data
            })
            
            self.workflow_data['api'] = {
                'status': 'success' if response.status_code in [200, 201] else 'failed',
                'status_code': response.status_code,
                'response_time': response.elapsed.total_seconds()
            }
            
            return response_data
            
        except Exception as e:
            self.save_json("02_api_exception.json", {"error": str(e)})
            print(f"💥 Error: {str(e)}")
            return None
    
    def step3_map_occupations(self, payload):
        """Step 3: Map occupations to AGP classifications"""
        
        print("\n" + "="*60)
        print("🎯 STEP 3: Mapping Occupations")
        print("="*60)
        
        if not self.occupation_mapper:
            self.occupation_mapper = OccupationMapper()
        
        mappings = []
        member_agp_map = {}  # Map relationship to AGP
        
        # Map proposer occupation
        proposer_occ = payload.get('proposer', {}).get('occupation', '')
        if proposer_occ:
            result = self.occupation_mapper.map_occupation(proposer_occ)
            mappings.append({
                'type': 'proposer',
                'input': proposer_occ,
                'result': result
            })
            
            if result['success']:
                pm = result['primary_match']
                print(f"👤 Proposer: {proposer_occ} → {pm['matched_occupation']} (AGP: {pm['agp_classification']})")
        
        # Map member occupations - each member gets their own AGP
        for member in payload.get('memberDetails', []):
            occ = member.get('occupation', '')
            rel = member.get('relationship', 'Unknown')
            
            if occ:
                result = self.occupation_mapper.map_occupation(occ)
                mappings.append({
                    'type': 'member',
                    'relationship': rel,
                    'input': occ,
                    'result': result
                })
                
                if result['success']:
                    pm = result['primary_match']
                    agp = pm['agp_classification']
                    member_agp_map[rel] = agp
                    print(f"👤 {rel}: {occ} → {pm['matched_occupation']} (AGP: {agp})")
                else:
                    # Default to 'A' if mapping fails
                    member_agp_map[rel] = 'A'
                    print(f"👤 {rel}: {occ} → No match found (Default AGP: A)")
            else:
                # No occupation provided, default to 'A'
                member_agp_map[rel] = 'A'
                print(f"👤 {rel}: No occupation (Default AGP: A)")
        
        self.save_json("03_occupation_mappings.json", {
            "timestamp": datetime.now().isoformat(),
            "mappings": mappings,
            "member_agp_map": member_agp_map
        })
        
        self.workflow_data['occupation_mappings'] = mappings
        self.workflow_data['member_agp_map'] = member_agp_map
        
        # Get primary AGP (from Self member or first member)
        primary_agp = 'A'
        for m in mappings:
            if m.get('relationship') == 'Self':
                if m['result']['success']:
                    primary_agp = m['result']['primary_match']['agp_classification']
                    break
        
        self.workflow_data['primary_agp'] = primary_agp
        print(f"\n🎯 Member-specific AGP Classifications: {member_agp_map}")
        print(f"🎯 Primary AGP (Self): {primary_agp}")
        
        return mappings, member_agp_map
    
    def step4_match_coverage(self, payload, member_agp_map):
        """Step 4: Match coverage based on criteria with member-specific AGP"""
        
        print("\n" + "="*60)
        print("📋 STEP 4: Matching Coverage Rules")
        print("="*60)
        
        if self.state:
            print(f"📍 Using State filter: {self.state}")
        
        if not self.coverage_matcher:
            self.coverage_matcher = CoverageMatcher()
        
        # Match coverage for each member with their specific AGP
        coverage_result = self.coverage_matcher.match_coverage(payload, member_agp_map, self.state)
        
        self.save_json("04_coverage_matching.json", {
            "timestamp": datetime.now().isoformat(),
            "member_agp_map": member_agp_map,
            "state": self.state,
            "result": coverage_result
        })
        
        self.workflow_data['coverage_matching'] = coverage_result
        self.workflow_data['state'] = self.state
        
        if coverage_result['success']:
            print(f"\n📊 Summary:")
            print(f"   Total rules checked: {coverage_result['total_rules_checked']}")
            print(f"   Total matching rules: {coverage_result['total_matching_rules']}")
            print(f"   Highest Rule Score: {coverage_result['highest_rule_score']}")
            print(f"   Rules with highest score: {coverage_result['rules_with_highest_score']}")
        
        return coverage_result
    
    def step5_compare_response(self, coverage_result, api_response):
        """Step 5: Compare expected coverage with API response"""
        
        print("\n" + "="*60)
        print("🔍 STEP 5: Comparing with API Response")
        print("="*60)
        
        comparison = self.coverage_matcher.compare_with_api_response(coverage_result, api_response)
        
        self.save_json("05_coverage_comparison.json", {
            "timestamp": datetime.now().isoformat(),
            "comparison": comparison
        })
        
        self.workflow_data['coverage_comparison'] = comparison
        
        print(f"📊 API Coverages Found: {comparison['total_api_coverages']}")
        
        for comp in comparison.get('rule_comparisons', []):
            print(f"\n   Rule {comp['rule_id']} (Score: {comp['rule_score']}):")
            print(f"      Mandatory: {comp['mandatory']['match_percentage']}% ({comp['mandatory']['count_found']}/{comp['mandatory']['count_expected']})")
            print(f"      Optional: {comp['optional']['match_percentage']}% ({comp['optional']['count_found']}/{comp['optional']['count_expected']})")
        
        return comparison
    
    def step6_generate_markdown_report(self, payload, api_response):
        """Step 6: Generate detailed markdown report"""
        
        print("\n" + "="*60)
        print("📝 STEP 6: Generating Markdown Report")
        print("="*60)
        
        report = self._build_markdown_report(payload, api_response)
        
        report_path = os.path.join(self.session_folder, "06_detailed_report.md")
        with open(report_path, 'w') as f:
            f.write(report)
        
        print(f"✅ Report saved: {report_path}")
        
        return report
    
    def _build_markdown_report(self, payload, api_response):
        """Build the detailed markdown report"""
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        coverage = self.workflow_data.get('coverage_matching', {})
        comparison = self.workflow_data.get('coverage_comparison', {})
        
        report = f"""# TATA AIG API Test Report

**Generated:** {timestamp} | **Session:** {self.session_folder}

---

## 📋 Summary

| Metric | Value | | Metric | Value |
|--------|-------|---|--------|-------|
| API Status | {'✅' if self.workflow_data.get('api', {}).get('status') == 'success' else '❌'} {self.workflow_data.get('api', {}).get('response_time', 0):.2f}s | | Primary AGP | **{self.workflow_data.get('primary_agp', 'N/A')}** |
| State | {self.workflow_data.get('state') or 'Any'} | | Matching Rules | {coverage.get('total_matching_rules', 0)}/{coverage.get('total_rules_checked', 0)} |
| Channel | {payload.get('producerType', 'N/A')} | | Highest Score | {coverage.get('highest_rule_score', 'N/A')} |

**Members:** {', '.join([f"{m.get('relationship')} (Age {self.coverage_matcher.calculate_age(m.get('dob', ''))})" for m in payload.get('memberDetails', [])])}

---

## 📊 API Response

"""
        # Extract API status and message safely
        api_status = 'N/A'
        api_message = 'No response'
        
        if api_response and isinstance(api_response, dict):
            outer_data = api_response.get('data', {})
            if isinstance(outer_data, dict):
                api_status = outer_data.get('statusCode', 'N/A')
                api_message = outer_data.get('message', 'N/A')
        
        report += f"""**Status:** {api_status}  
**Message:** {api_message}

"""
        # API Response Section
        if api_response and isinstance(api_response, dict):
            outer_data = api_response.get('data', {})
            
            if isinstance(outer_data, dict):
                inner_data = outer_data.get('data', {})
            else:
                inner_data = {}
            
            if isinstance(inner_data, dict):
                quotes = inner_data.get('quotes', [])
            else:
                quotes = []
            
            if quotes:
                quote = quotes[0]
                report += f"""
**Quote:** {quote.get('quoteNo', 'N/A')} | **Premium:** ₹{quote.get('premium', 0):,.2f}

"""
                addon_covers = quote.get('addonCovers', {})
                if addon_covers:
                    by_relationship = {}
                    for cover_key, cover_data in addon_covers.items():
                        rel = cover_data.get('relationship', 'Unknown')
                        if rel not in by_relationship:
                            by_relationship[rel] = []
                        base_code = cover_key.split('_')[0] if '_' in cover_key else cover_key
                        if cover_data.get('opted'):
                            by_relationship[rel].append(base_code)
                    
                    for relationship, codes in by_relationship.items():
                        report += f"**{relationship} Coverages:** `{', '.join(sorted(codes))}`\n\n"
        
        report += """
---

## 📋 Expected Coverage (Matched Rules)

"""
        
        # Member status - condensed
        member_status = coverage.get('member_coverage_status', {})
        if member_status:
            for member_rel, status in member_status.items():
                if status.get('has_rules'):
                    report += f"**{member_rel}:** {status.get('rule_count', 0)} rules matched (Age: {status.get('age')}, {status.get('employment_type')})\n\n"
                else:
                    reasons = status.get('reasons', [])
                    report += f"**{member_rel}:** ❌ No rules (Age: {status.get('age')}, {status.get('employment_type')}) - {reasons[0] if reasons else 'N/A'}\n\n"
        
        if coverage.get('success') and coverage.get('matched_rules'):
            for i, rule in enumerate(coverage['matched_rules'], 1):
                mandatory_codes = [d['code'] for d in rule['mandatory_coverage']['details']]
                optional_codes = [d['code'] for d in rule['optional_coverage']['details']]
                
                report += f"""
### Rule {rule['rule_id']} (Score: {rule['rule_score']}) - {rule['member_type']} / {rule['occupation_type']}

**Criteria:** AGP {rule['risk_class']}, Age {rule['age_range']}, Income {rule['income_range']}, Tenure {rule['tenure_range']}

**Mandatory ({len(mandatory_codes)}):** `{', '.join(mandatory_codes)}`  
**Optional ({len(optional_codes)}):** `{', '.join(optional_codes)}`

"""
        else:
            report += "\n❌ No matching coverage rules found.\n"
        
        report += """
---

## 🔍 Comparison (Expected vs Actual)

"""
        
        if comparison.get('rule_comparisons'):
            report += f"**API Coverages Found:** {comparison.get('total_api_coverages', 0)}\n\n"
            
            # Condensed comparison table
            report += "| Rule | Member | Mandatory Match | Optional Match | Overall |\n"
            report += "|------|--------|-----------------|----------------|----------|\n"
            
            for comp in comparison['rule_comparisons']:
                mand_pct = comp['mandatory']['match_percentage']
                opt_pct = comp['optional']['match_percentage']
                avg_pct = round((mand_pct + opt_pct) / 2, 1)
                mand_str = f"{comp['mandatory']['count_found']}/{comp['mandatory']['count_expected']} ({mand_pct}%)"
                opt_str = f"{comp['optional']['count_found']}/{comp['optional']['count_expected']} ({opt_pct}%)"
                
                report += f"| {comp['rule_id']} | {comp.get('member_type', 'N/A')} | {mand_str} | {opt_str} | {avg_pct}% |\n"
            
            report += "\n"
        else:
            report += "⚠️ No comparison available (API returned no quotes)\n\n"
        
        report += f"""
---

## 📁 Generated Files

| File | Description |
|------|-------------|
| `01_token_request.json` | Token generation request |
| `01_token_response.json` | Token generation response |
| `02_api_request.json` | Main API request payload |
| `02_api_response.json` | Complete API response |
| `03_occupation_mappings.json` | Occupation to AGP mappings |
| `04_coverage_matching.json` | Coverage rule matching results |
| `05_coverage_comparison.json` | Expected vs actual comparison |
| `06_detailed_report.md` | This report |

---

*Report generated by TATA AIG API Workflow System*  
*Session: {self.session_folder}*
"""
        
        return report
    
    def run(self, payload=None):
        """Run the complete workflow"""
        
        print("🏢 TATA AIG Complete API Workflow")
        print("🔄 Flow: Token → API → Occupation → Coverage → Report")
        
        if not payload:
            payload = {
                "lob": "PA",
                "source": "TATA-AIG",
                "businessType": "New Business",
                "prevPolicyEndDate": "",
                "portability": False,
                "tenure": 5,
                "typeOfProduct": "Retail",
                "isEmployee": False,
                "goGreen": False,
                "solId": "",
                "producerCode": "8826000979",
                "producerType": "Agency",
                "ipAddress": "1.2.3.4",
                "isExistingCustomer": False,
                "branchLocation": "MUMBAI",
                "loginEmail": "",
                "policyStartDate": "10/11/2025",
                "policyEndDate": "10/11/2026",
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
                    },
                    {
                        "dob": "01/01/1956",
                        "relationship": "Spouse",
                        "gender": "Female",
                        "occupation": "Air Traffic Controller",
                        "employmentType": "Self employed",
                        "annualIncome": 1000000
                    }
                ]
            }
        
        # Step 1: Generate Token
        if not self.step1_generate_token():
            print("❌ Workflow failed at token generation")
            return False
        
        # Step 2: Hit API
        api_response = self.step2_hit_api(payload)
        
        # Step 3: Map Occupations
        mappings, member_agp_map = self.step3_map_occupations(payload)
        
        # Step 4: Match Coverage
        coverage_result = self.step4_match_coverage(payload, member_agp_map)
        
        # Step 5: Compare with Response
        if coverage_result['success'] and api_response:
            self.step5_compare_response(coverage_result, api_response)
        
        # Step 6: Generate Markdown Report
        self.step6_generate_markdown_report(payload, api_response)
        
        # Final summary
        print("\n" + "="*60)
        print("🏁 WORKFLOW COMPLETED")
        print("="*60)
        print(f"📁 Results: {self.session_folder}")
        print(f"📝 Report: {self.session_folder}/06_detailed_report.md")
        
        return True


def main():
    import sys
    
    # Check for state argument
    state = None
    if len(sys.argv) > 1:
        state = sys.argv[1]
        print(f"📍 State filter provided: {state}")
    else:
        # Prompt for state input
        state_input = input("Enter State for coverage matching (or press Enter to skip): ").strip()
        if state_input:
            state = state_input
    
    workflow = CompleteWorkflow(state=state)
    workflow.run()


if __name__ == "__main__":
    main()