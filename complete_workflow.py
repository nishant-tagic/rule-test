#!/usr/bin/env python3
"""
TATA AIG Complete API Workflow with Coverage Matching
Flow: Token → API → Occupation Mapping → Coverage Matching → Markdown Report → Excel Report
Supports multiple matching rules with Rule Score prioritization
"""

import requests
import json
import os
import pandas as pd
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
    
    def step5_generate_markdown_report(self, payload, api_response):
        """Step 5: Generate detailed markdown report"""
        
        print("\n" + "="*60)
        print("📝 STEP 5: Generating Markdown Report")
        print("="*60)
        
        report = self._build_markdown_report(payload, api_response)
        
        report_path = os.path.join(self.session_folder, "05_detailed_report.md")
        with open(report_path, 'w') as f:
            f.write(report)
        
        print(f"✅ Report saved: {report_path}")
        
        return report
    
    def step6_generate_excel_report(self, payload, api_response):
        """Step 6: Generate detailed Excel report"""
        
        print("\n" + "="*60)
        print("📊 STEP 6: Generating Excel Report")
        print("="*60)
        
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        from openpyxl.utils import get_column_letter
        
        wb = Workbook()
        wb.remove(wb.active)  # Remove default sheet
        
        # Sheet 1: Summary
        ws_summary = wb.create_sheet("Summary")
        self._build_summary_sheet(ws_summary, payload, api_response)
        
        # Sheet 2: API Response Details
        ws_api = wb.create_sheet("API Response")
        self._build_api_response_sheet(ws_api, api_response)
        
        # Sheet 3: Occupation Mappings
        ws_occ = wb.create_sheet("Occupation Mappings")
        self._build_occupation_sheet(ws_occ)
        
        # Sheet 4: Expected Coverage Rules
        ws_expected = wb.create_sheet("Expected Coverage")
        self._build_expected_coverage_sheet(ws_expected)
        
        # Sheet 5: Coverage Comparison
        ws_comparison = wb.create_sheet("Coverage Comparison")
        self._build_comparison_sheet(ws_comparison, api_response)
        
        # Sheet 6: Premium Breakup
        ws_premium = wb.create_sheet("Premium Breakup")
        self._build_premium_sheet(ws_premium, api_response)
        
        # Save Excel file
        excel_path = os.path.join(self.session_folder, "06_detailed_report.xlsx")
        wb.save(excel_path)
        
        print(f"✅ Excel Report saved: {excel_path}")
        
        return excel_path
    
    def _build_summary_sheet(self, ws, payload, api_response):
        """Build summary sheet"""
        from openpyxl.styles import Font, PatternFill, Alignment
        
        # Title
        ws['A1'] = 'TATA AIG API Test Report - Summary'
        ws['A1'].font = Font(size=16, bold=True)
        ws.merge_cells('A1:D1')
        
        # Timestamp
        ws['A2'] = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        ws['A3'] = f"Session: {self.session_folder}"
        
        # Summary metrics
        row = 5
        ws[f'A{row}'] = 'Metric'
        ws[f'B{row}'] = 'Value'
        ws[f'A{row}'].font = Font(bold=True)
        ws[f'B{row}'].font = Font(bold=True)
        ws[f'A{row}'].fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
        ws[f'B{row}'].fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
        ws[f'A{row}'].font = Font(bold=True, color='FFFFFF')
        ws[f'B{row}'].font = Font(bold=True, color='FFFFFF')
        
        row += 1
        coverage = self.workflow_data.get('coverage_matching', {})
        
        metrics = [
            ('API Status', '✅ Success' if self.workflow_data.get('api', {}).get('status') == 'success' else '❌ Failed'),
            ('Response Time', f"{self.workflow_data.get('api', {}).get('response_time', 0):.2f}s"),
            ('Primary AGP', self.workflow_data.get('primary_agp', 'N/A')),
            ('State', self.workflow_data.get('state') or 'Any'),
            ('Channel', payload.get('producerType', 'N/A')),
            ('Matching Rules', f"{coverage.get('total_matching_rules', 0)}/{coverage.get('total_rules_checked', 0)}"),
            ('Highest Score', str(coverage.get('highest_rule_score', 'N/A'))),
        ]
        
        for metric, value in metrics:
            ws[f'A{row}'] = metric
            ws[f'B{row}'] = value
            row += 1
        
        # Members info
        row += 1
        ws[f'A{row}'] = 'Members'
        ws[f'A{row}'].font = Font(bold=True)
        row += 1
        
        for member in payload.get('memberDetails', []):
            age = self.coverage_matcher.calculate_age(member.get('dob', ''))
            ws[f'A{row}'] = f"{member.get('relationship')} (Age {age})"
            ws[f'B{row}'] = member.get('occupation', 'N/A')
            row += 1
        
        # Auto-size columns
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 40
    
    def _build_api_response_sheet(self, ws, api_response):
        """Build API response sheet"""
        from openpyxl.styles import Font, PatternFill
        
        ws['A1'] = 'API Response Details'
        ws['A1'].font = Font(size=14, bold=True)
        ws.merge_cells('A1:D1')
        
        row = 3
        if api_response and isinstance(api_response, dict):
            ws[f'A{row}'] = 'Status Code'
            ws[f'B{row}'] = api_response.get('statusCode', 'N/A')
            row += 1
            ws[f'A{row}'] = 'Message'
            ws[f'B{row}'] = api_response.get('message', 'N/A')
            row += 2
            
            inner_data = api_response.get('data', {})
            if isinstance(inner_data, dict):
                quotes = inner_data.get('quotes', [])
                if quotes:
                    quote = quotes[0]
                    
                    ws[f'A{row}'] = 'Quote Details'
                    ws[f'A{row}'].font = Font(bold=True, size=12)
                    row += 1
                    
                    ws[f'A{row}'] = 'Field'
                    ws[f'B{row}'] = 'Value'
                    ws[f'A{row}'].font = Font(bold=True)
                    ws[f'B{row}'].font = Font(bold=True)
                    ws[f'A{row}'].fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
                    ws[f'B{row}'].fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
                    ws[f'A{row}'].font = Font(bold=True, color='FFFFFF')
                    ws[f'B{row}'].font = Font(bold=True, color='FFFFFF')
                    row += 1
                    
                    quote_fields = [
                        ('Quote Number', quote.get('quoteNo', 'N/A')),
                        ('Product Code', quote.get('productCode', 'N/A')),
                        ('Product Name', quote.get('productName', 'N/A')),
                        ('Plan Type', quote.get('planType', 'N/A')),
                        ('Tenure', f"{quote.get('tenure', 'N/A')} years"),
                        ('Total Premium', f"₹{quote.get('premium', 0):,.2f}"),
                        ('Is Finalized', str(quote.get('isFinalize', False))),
                    ]
                    
                    for field, value in quote_fields:
                        ws[f'A{row}'] = field
                        ws[f'B{row}'] = value
                        row += 1
        
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 50
    
    def _build_occupation_sheet(self, ws):
        """Build occupation mappings sheet"""
        from openpyxl.styles import Font, PatternFill
        from openpyxl.utils import get_column_letter
        
        ws['A1'] = 'Occupation Mappings'
        ws['A1'].font = Font(size=14, bold=True)
        ws.merge_cells('A1:G1')
        
        # Headers
        row = 3
        headers = ['Type', 'Relationship', 'Input Occupation', 'Matched Occupation', 'AGP', 'Match Type', 'Confidence']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col)
            cell.value = header
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
        
        # Data
        row += 1
        mappings = self.workflow_data.get('occupation_mappings', [])
        for mapping in mappings:
            m_type = mapping.get('type', 'N/A')
            rel = mapping.get('relationship', 'N/A' if m_type == 'proposer' else 'N/A')
            input_occ = mapping.get('input', 'N/A')
            result = mapping.get('result', {})
            
            if result.get('success'):
                pm = result.get('primary_match', {})
                matched_occ = pm.get('matched_occupation', 'N/A')
                agp = pm.get('agp_classification', 'N/A')
                match_type = pm.get('match_type', 'N/A')
                confidence = pm.get('confidence', 'N/A')
            else:
                matched_occ = 'No match'
                agp = 'N/A'
                match_type = 'N/A'
                confidence = 'N/A'
            
            ws.cell(row=row, column=1).value = m_type
            ws.cell(row=row, column=2).value = rel
            ws.cell(row=row, column=3).value = input_occ
            ws.cell(row=row, column=4).value = matched_occ
            ws.cell(row=row, column=5).value = agp
            ws.cell(row=row, column=6).value = match_type
            ws.cell(row=row, column=7).value = confidence
            row += 1
        
        # Auto-size columns
        for col in range(1, 8):
            ws.column_dimensions[get_column_letter(col)].width = 20
    
    def _build_expected_coverage_sheet(self, ws):
        """Build expected coverage rules sheet"""
        from openpyxl.styles import Font, PatternFill
        from openpyxl.utils import get_column_letter
        
        ws['A1'] = 'Expected Coverage Rules'
        ws['A1'].font = Font(size=14, bold=True)
        ws.merge_cells('A1:J1')
        
        coverage = self.workflow_data.get('coverage_matching', {})
        
        if coverage.get('success') and coverage.get('matched_rules'):
            # Headers
            row = 3
            headers = ['Member Type', 'Rule ID', 'Score', 'Occupation Type', 'AGP', 'Age Range', 
                      'Income Range', 'Tenure', 'Mandatory Coverages', 'Optional Coverages']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=row, column=col)
                cell.value = header
                cell.font = Font(bold=True, color='FFFFFF')
                cell.fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
            
            # Data
            row += 1
            for rule in coverage['matched_rules']:
                mandatory_codes = ', '.join([d['code'] for d in rule['mandatory_coverage']['details']])
                optional_codes = ', '.join([d['code'] for d in rule['optional_coverage']['details']])
                
                ws.cell(row=row, column=1).value = rule['member_type']
                ws.cell(row=row, column=2).value = rule['rule_id']
                ws.cell(row=row, column=3).value = rule['rule_score']
                ws.cell(row=row, column=4).value = rule['occupation_type']
                ws.cell(row=row, column=5).value = rule['risk_class']
                ws.cell(row=row, column=6).value = rule['age_range']
                ws.cell(row=row, column=7).value = rule['income_range']
                ws.cell(row=row, column=8).value = rule['tenure_range']
                ws.cell(row=row, column=9).value = mandatory_codes
                ws.cell(row=row, column=10).value = optional_codes
                row += 1
        else:
            ws['A3'] = 'No matching coverage rules found'
        
        # Auto-size columns
        for col in range(1, 11):
            ws.column_dimensions[get_column_letter(col)].width = 18
    
    def _build_comparison_sheet(self, ws, api_response):
        """Build coverage comparison sheet"""
        from openpyxl.styles import Font, PatternFill
        from openpyxl.utils import get_column_letter
        
        ws['A1'] = 'Coverage Comparison: API vs Expected'
        ws['A1'].font = Font(size=14, bold=True)
        ws.merge_cells('A1:K1')
        
        coverage = self.workflow_data.get('coverage_matching', {})
        
        if not (api_response and isinstance(api_response, dict) and coverage.get('success') and coverage.get('matched_rules')):
            ws['A3'] = 'Comparison not available'
            return
        
        inner_data = api_response.get('data', {})
        if not isinstance(inner_data, dict):
            return
        
        quotes = inner_data.get('quotes', [])
        if not quotes:
            return
        
        quote = quotes[0]
        addon_covers = quote.get('addonCovers', {})
        
        if not addon_covers:
            return
        
        # Get packages information for ruleId mapping
        packages = quote.get('packages', {})
        
        # Group addon covers
        groups = {}
        for cover_key, cover_data in addon_covers.items():
            if '_G' in cover_key:
                group_num = cover_key.split('_G')[1]
                relationship = cover_data.get('relationship', 'Unknown')
                
                # Get ruleId from packages section
                rule_id = None
                package_key = f'G{group_num}'
                if package_key in packages:
                    rule_id = packages[package_key].get('ruleId')
                
                if group_num not in groups:
                    groups[group_num] = {
                        'rule_id': rule_id,
                        'relationship': relationship,
                        'covers': []
                    }
                
                cover_code = cover_key.split('_')[0] if '_' in cover_key else cover_key
                groups[group_num]['covers'].append({
                    'code': cover_code,
                    'name': cover_data.get('name', 'N/A'),
                    'is_mandatory': cover_data.get('isMandatory', False),
                    'opted': cover_data.get('opted', False)
                })
        
        # Create rules lookup
        rules_lookup = {}
        for rule in coverage.get('matched_rules', []):
            rule_id_val = rule['rule_id']
            # Skip rules with NaN rule_id
            if pd.isna(rule_id_val):
                continue
            rule_id = str(int(rule_id_val))
            rules_lookup[rule_id] = rule
        
        # Headers
        row = 3
        headers = ['Group', 'Relationship', 'Rule ID', 'Status', 'Mandatory Match', 'Mandatory Missing', 
                  'Mandatory Extra', 'Optional Match', 'Optional Missing', 'Optional Extra', 'Overall Status']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col)
            cell.value = header
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
        
        # Data
        row += 1
        for group_num in sorted(groups.keys(), key=lambda x: int(x)):
            group_data = groups[group_num]
            rule_id = str(int(group_data['rule_id'])) if group_data['rule_id'] else None
            relationship = group_data['relationship']
            
            if rule_id and rule_id in rules_lookup:
                rule = rules_lookup[rule_id]
                
                expected_mandatory = set([d['code'] for d in rule['mandatory_coverage']['details']])
                expected_optional = set([d['code'] for d in rule['optional_coverage']['details']])
                
                actual_mandatory = set([c['code'] for c in group_data['covers'] if c['is_mandatory']])
                actual_optional = set([c['code'] for c in group_data['covers'] if not c['is_mandatory']])
                
                mandatory_match = expected_mandatory & actual_mandatory
                mandatory_missing = expected_mandatory - actual_mandatory
                mandatory_extra = actual_mandatory - expected_mandatory
                
                optional_match = expected_optional & actual_optional
                optional_missing = expected_optional - actual_optional
                optional_extra = actual_optional - expected_optional
                
                mandatory_has_issues = bool(mandatory_missing or mandatory_extra)
                optional_has_issues = bool(optional_missing or optional_extra)
                
                if not mandatory_has_issues and not optional_has_issues:
                    overall_status = '✅ Perfect'
                    fill_color = '90EE90'
                elif mandatory_has_issues:
                    overall_status = '⚠️ Mandatory Issues'
                    fill_color = 'FFB6C1'
                else:
                    overall_status = 'ℹ️ Optional Issues'
                    fill_color = 'FFFFE0'
                
                ws.cell(row=row, column=1).value = f"G{group_num}"
                ws.cell(row=row, column=2).value = relationship
                ws.cell(row=row, column=3).value = rule_id
                ws.cell(row=row, column=4).value = 'Selected' if any(c['opted'] for c in group_data['covers']) else 'Available'
                ws.cell(row=row, column=5).value = ', '.join(sorted(mandatory_match))
                ws.cell(row=row, column=6).value = ', '.join(sorted(mandatory_missing)) if mandatory_missing else 'None'
                ws.cell(row=row, column=7).value = ', '.join(sorted(mandatory_extra)) if mandatory_extra else 'None'
                ws.cell(row=row, column=8).value = ', '.join(sorted(optional_match))
                ws.cell(row=row, column=9).value = ', '.join(sorted(optional_missing)) if optional_missing else 'None'
                ws.cell(row=row, column=10).value = ', '.join(sorted(optional_extra)) if optional_extra else 'None'
                ws.cell(row=row, column=11).value = overall_status
                
                # Color code the overall status
                ws.cell(row=row, column=11).fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type='solid')
                
                row += 1
        
        # Auto-size columns
        for col in range(1, 12):
            ws.column_dimensions[get_column_letter(col)].width = 20
    
    def _build_premium_sheet(self, ws, api_response):
        """Build premium breakup sheet"""
        from openpyxl.styles import Font, PatternFill
        
        ws['A1'] = 'Premium Breakup'
        ws['A1'].font = Font(size=14, bold=True)
        ws.merge_cells('A1:B1')
        
        if not (api_response and isinstance(api_response, dict)):
            ws['A3'] = 'No premium data available'
            return
        
        inner_data = api_response.get('data', {})
        if not isinstance(inner_data, dict):
            return
        
        quotes = inner_data.get('quotes', [])
        if not quotes:
            return
        
        quote = quotes[0]
        premium_breakup = quote.get('premiumBreakup', {})
        
        if not premium_breakup:
            ws['A3'] = 'No premium breakup available'
            return
        
        # Headers
        row = 3
        ws[f'A{row}'] = 'Component'
        ws[f'B{row}'] = 'Amount (₹)'
        ws[f'A{row}'].font = Font(bold=True, color='FFFFFF')
        ws[f'B{row}'].font = Font(bold=True, color='FFFFFF')
        ws[f'A{row}'].fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
        ws[f'B{row}'].fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
        
        # Main components
        row += 1
        components = [
            ('Total Premium', premium_breakup.get('premium', 0)),
            ('Base Premium', premium_breakup.get('basePremium', 0)),
            ('Premium (without GST)', premium_breakup.get('premiumWithoutGST', 0)),
            ('Addon Covers Premium', premium_breakup.get('addonCoversPremium', 0)),
            ('Total Loading', premium_breakup.get('totalLoading', 0)),
            ('Total Discount', premium_breakup.get('totalDiscount', 0)),
            ('Adjustment Amount', premium_breakup.get('adjustmentAmount', 0)),
        ]
        
        for component, amount in components:
            ws[f'A{row}'] = component
            ws[f'B{row}'] = f"{amount:,.2f}"
            if component == 'Total Premium':
                ws[f'A{row}'].font = Font(bold=True)
                ws[f'B{row}'].font = Font(bold=True)
            row += 1
        
        # Discounts
        additional_discount = premium_breakup.get('additionalDiscount', {})
        if additional_discount:
            row += 1
            ws[f'A{row}'] = 'Discounts'
            ws[f'A{row}'].font = Font(bold=True, size=12)
            row += 1
            
            ws[f'A{row}'] = 'Type'
            ws[f'B{row}'] = 'Percentage'
            ws[f'C{row}'] = 'Value (₹)'
            ws[f'A{row}'].font = Font(bold=True)
            ws[f'B{row}'].font = Font(bold=True)
            ws[f'C{row}'].font = Font(bold=True)
            row += 1
            
            for disc_type, disc_data in additional_discount.items():
                if isinstance(disc_data, dict):
                    ws[f'A{row}'] = disc_type.replace('_', ' ').title()
                    ws[f'B{row}'] = f"{disc_data.get('percentage', 0)}%"
                    ws[f'C{row}'] = f"{disc_data.get('value', 0):,.2f}"
                    row += 1
        
        # Loadings
        additional_loading = premium_breakup.get('additionalLoading', {})
        if additional_loading:
            row += 1
            ws[f'A{row}'] = 'Loadings'
            ws[f'A{row}'].font = Font(bold=True, size=12)
            row += 1
            
            ws[f'A{row}'] = 'Type'
            ws[f'B{row}'] = 'Percentage'
            ws[f'C{row}'] = 'Value (₹)'
            ws[f'A{row}'].font = Font(bold=True)
            ws[f'B{row}'].font = Font(bold=True)
            ws[f'C{row}'].font = Font(bold=True)
            row += 1
            
            for load_type, load_data in additional_loading.items():
                if isinstance(load_data, dict):
                    ws[f'A{row}'] = load_type.replace('_', ' ').title()
                    ws[f'B{row}'] = f"{load_data.get('percentage', 0)}%"
                    ws[f'C{row}'] = f"{load_data.get('value', 0):,.2f}"
                    row += 1
        
        # Auto-size columns
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 20
    
    def _build_markdown_report(self, payload, api_response):
        """Build the detailed markdown report"""
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        coverage = self.workflow_data.get('coverage_matching', {})
        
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
            api_status = api_response.get('statusCode', 'N/A')
            api_message = api_response.get('message', 'N/A')
        
        report += f"""**Status:** {api_status}  
**Message:** {api_message}

"""
        # API Response Section
        if api_response and isinstance(api_response, dict):
            inner_data = api_response.get('data', {})
            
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

## 📡 API Response Details

### Token Response
"""
        
        # Add Token Response Table
        token_data = self.workflow_data.get('token', {})
        if token_data:
            report += """
| Field | Value |
|-------|-------|
"""
            report += f"| Status | {token_data.get('status', 'N/A')} |\n"
            report += f"| Expires In | {token_data.get('expires_in', 'N/A')}s |\n"
        
        report += """
### Occupation Mappings
"""
        
        # Add Occupation Mappings Table
        mappings = self.workflow_data.get('occupation_mappings', [])
        if mappings:
            report += """
| Type | Relationship | Input Occupation | Matched Occupation | AGP | Match Type | Confidence |
|------|--------------|------------------|-------------------|-----|------------|------------|
"""
            for mapping in mappings:
                m_type = mapping.get('type', 'N/A')
                rel = mapping.get('relationship', 'N/A' if m_type == 'proposer' else 'N/A')
                input_occ = mapping.get('input', 'N/A')
                result = mapping.get('result', {})
                
                if result.get('success'):
                    pm = result.get('primary_match', {})
                    matched_occ = pm.get('matched_occupation', 'N/A')
                    agp = pm.get('agp_classification', 'N/A')
                    match_type = pm.get('match_type', 'N/A')
                    confidence = pm.get('confidence', 'N/A')
                else:
                    matched_occ = 'No match'
                    agp = 'N/A'
                    match_type = 'N/A'
                    confidence = 'N/A'
                
                report += f"| {m_type} | {rel} | {input_occ} | {matched_occ} | {agp} | {match_type} | {confidence} |\n"
        
        report += """
### Quote Details
"""
        
        # Add Quote Details Table
        if api_response and isinstance(api_response, dict):
            inner_data = api_response.get('data', {})
            
            if isinstance(inner_data, dict):
                quotes = inner_data.get('quotes', [])
            else:
                quotes = []
            
            if quotes:
                quote = quotes[0]
                report += """
| Field | Value |
|-------|-------|
"""
                report += f"| Quote Number | {quote.get('quoteNo', 'N/A')} |\n"
                report += f"| Product Code | {quote.get('productCode', 'N/A')} |\n"
                report += f"| Product Name | {quote.get('productName', 'N/A')} |\n"
                report += f"| Plan Type | {quote.get('planType', 'N/A')} |\n"
                report += f"| Tenure | {quote.get('tenure', 'N/A')} years |\n"
                report += f"| Total Premium | ₹{quote.get('premium', 0):,.2f} |\n"
                report += f"| Is Finalized | {quote.get('isFinalize', False)} |\n"
                
                # Premium Breakup
                premium_breakup = quote.get('premiumBreakup', {})
                if premium_breakup:
                    report += """
### Premium Breakup
"""
                    report += """
| Component | Value |
|-----------|-------|
"""
                    report += f"| Base Premium | ₹{premium_breakup.get('basePremium', 0):,.2f} |\n"
                    report += f"| Premium (with GST) | ₹{premium_breakup.get('premium', 0):,.2f} |\n"
                    report += f"| Premium (without GST) | ₹{premium_breakup.get('premiumWithoutGST', 0):,.2f} |\n"
                    report += f"| Addon Covers Premium | ₹{premium_breakup.get('addonCoversPremium', 0):,.2f} |\n"
                    report += f"| Total Loading | ₹{premium_breakup.get('totalLoading', 0):,.2f} |\n"
                    report += f"| Total Discount | ₹{premium_breakup.get('totalDiscount', 0):,.2f} |\n"
                    report += f"| Adjustment Amount | ₹{premium_breakup.get('adjustmentAmount', 0):,.2f} |\n"
                    
                    # Discounts
                    additional_discount = premium_breakup.get('additionalDiscount', {})
                    if additional_discount:
                        report += """
### Discounts Applied
"""
                        report += """
| Discount Type | Percentage | Value |
|---------------|------------|-------|
"""
                        for disc_type, disc_data in additional_discount.items():
                            if isinstance(disc_data, dict):
                                percentage = disc_data.get('percentage', 0)
                                value = disc_data.get('value', 0)
                                report += f"| {disc_type.replace('_', ' ').title()} | {percentage}% | ₹{value:,.2f} |\n"
                    
                    # Loadings
                    additional_loading = premium_breakup.get('additionalLoading', {})
                    if additional_loading:
                        report += """
### Loadings Applied
"""
                        report += """
| Loading Type | Percentage | Value |
|--------------|------------|-------|
"""
                        for load_type, load_data in additional_loading.items():
                            if isinstance(load_data, dict):
                                percentage = load_data.get('percentage', 0)
                                value = load_data.get('value', 0)
                                report += f"| {load_type.replace('_', ' ').title()} | {percentage}% | ₹{value:,.2f} |\n"
                
                # Premium Breakup Section
                report += """
### 💰 Premium Breakup Details
"""
                if premium_breakup:
                    report += """
| Component | Amount (₹) |
|-----------|------------|
"""
                    report += f"| **Total Premium** | **{premium_breakup.get('premium', 0):,.2f}** |\n"
                    report += f"| Base Premium | {premium_breakup.get('basePremium', 0):,.2f} |\n"
                    report += f"| Premium (without GST) | {premium_breakup.get('premiumWithoutGST', 0):,.2f} |\n"
                    report += f"| Addon Covers Premium | {premium_breakup.get('addonCoversPremium', 0):,.2f} |\n"
                    report += f"| Total Loading | {premium_breakup.get('totalLoading', 0):,.2f} |\n"
                    report += f"| Total Discount | {premium_breakup.get('totalDiscount', 0):,.2f} |\n"
                    report += f"| Adjustment Amount | {premium_breakup.get('adjustmentAmount', 0):,.2f} |\n"
                
                # Addon Covers by Group
                addon_covers = quote.get('addonCovers', {})
                if addon_covers:
                    # Get packages information for ruleId mapping
                    packages = quote.get('packages', {})
                    
                    # Group addon covers by group number
                    groups = {}
                    for cover_key, cover_data in addon_covers.items():
                        if '_G' in cover_key:
                            group_num = cover_key.split('_G')[1]
                            if group_num not in groups:
                                groups[group_num] = []
                            groups[group_num].append((cover_key, cover_data))
                    
                    # Package Summary Table
                    report += """
### 📦 Package Summary (Groups & Riders)
"""
                    report += """
| Package | Relationship | Rule ID | Status | Mandatory Riders | Optional Riders | Total Premium (₹) |
|---------|--------------|---------|--------|------------------|-----------------|-------------------|
"""
                    
                    # Sort groups numerically and create summary
                    for group_num in sorted(groups.keys(), key=lambda x: int(x)):
                        group_covers = groups[group_num]
                        
                        # Get relationship from first cover and rule ID from packages
                        first_cover = group_covers[0][1]
                        relationship = first_cover.get('relationship', 'N/A')
                        
                        # Get ruleId from packages section
                        package_key = f'G{group_num}'
                        rule_id = 'N/A'
                        if package_key in packages:
                            rule_id = packages[package_key].get('ruleId', 'N/A')
                        
                        # Check if any cover in this group is opted
                        group_opted = any(cover_data.get('opted', False) for _, cover_data in group_covers)
                        status = '✅ Selected' if group_opted else '⬜ Available'
                        
                        # Separate mandatory and optional riders
                        mandatory_riders = []
                        optional_riders = []
                        total_premium = 0
                        
                        for cover_key, cover_data in group_covers:
                            cover_code = cover_key.split('_')[0] if '_' in cover_key else cover_key
                            premium_val = cover_data.get('value', 0)
                            
                            if cover_data.get('isMandatory'):
                                mandatory_riders.append(cover_code)
                            else:
                                optional_riders.append(cover_code)
                            
                            # Only count premium for opted covers
                            if cover_data.get('opted', False):
                                total_premium += premium_val
                        
                        # Format rider lists
                        mandatory_str = ', '.join(sorted(set(mandatory_riders))) if mandatory_riders else 'None'
                        optional_str = ', '.join(sorted(set(optional_riders))) if optional_riders else 'None'
                        
                        report += f"| G{group_num} | {relationship} | {rule_id} | {status} | {mandatory_str} | {optional_str} | {total_premium:,.2f} |\n"
                    
                    report += """
### 📦 Addon Covers by Group
"""
                    
                    # Sort groups numerically
                    for group_num in sorted(groups.keys(), key=lambda x: int(x)):
                        group_covers = groups[group_num]
                        
                        # Get relationship from first cover and rule ID from packages
                        first_cover = group_covers[0][1]
                        relationship = first_cover.get('relationship', 'N/A')
                        
                        # Get ruleId from packages section
                        package_key = f'G{group_num}'
                        rule_id = 'N/A'
                        if package_key in packages:
                            rule_id = packages[package_key].get('ruleId', 'N/A')
                        
                        # Check if any cover in this group is opted
                        group_opted = any(cover_data.get('opted', False) for _, cover_data in group_covers)
                        opted_indicator = '✅ SELECTED' if group_opted else '⬜ Available'
                        
                        report += f"""
#### Group {group_num} - {relationship} (Rule ID: {rule_id}) {opted_indicator}

| Cover Code | Cover Name | Type | Opted | Sum Insured | Premium (₹) |
|------------|------------|------|-------|-------------|-------------|
"""
                        
                        for cover_key, cover_data in sorted(group_covers, key=lambda x: x[0]):
                            cover_code = cover_key.split('_')[0] if '_' in cover_key else cover_key
                            cover_name = cover_data.get('name', 'N/A')
                            is_mandatory = 'Mandatory' if cover_data.get('isMandatory') else 'Optional'
                            opted = '✓' if cover_data.get('opted') else '✗'
                            
                            si_data = cover_data.get('sumInsured', {})
                            if isinstance(si_data, dict):
                                si_value = si_data.get('value')
                                if si_value is not None:
                                    sum_insured = f"₹{si_value:,.0f}"
                                else:
                                    sum_insured = 'N/A'
                            else:
                                sum_insured = 'N/A'
                            
                            premium_val = cover_data.get('value', 0)
                            
                            report += f"| {cover_code} | {cover_name} | {is_mandatory} | {opted} | {sum_insured} | {premium_val:,.2f} |\n"
        
        # Get criteria values for the filtering details section
        state_value = self.workflow_data.get('state', 'Any')
        channel_value = payload.get('producerType', 'N/A')
        business_type_value = payload.get('businessType', 'N/A')
        tenure_value = payload.get('tenure', 'N/A')
        
        report += f"""
---

## 📊 Excel Filtering Logic - How Expected Coverage is Determined

The system applies **9 different filters** to the Excel file `ASGP_Coverage_Master_Day1_Sample_Draft_test_V4.xlsx` to determine expected coverage rules:

### 📋 Excel File Structure
- **Main Sheet:** `Applicability_Rules` (240 total rules)
- **Supporting Sheets:** `Cover Codes` (50 codes), `Age Slab`, `Tenure Slab`

### 🎯 Filtering Criteria Applied

#### 1️⃣ **STATE FILTER**
- **Excel Column:** `State`
- **Logic:** `rule_state == input_state OR rule_state is blank/NaN`
- **Applied:** `State = "{state_value}" OR State = blank`

#### 2️⃣ **CHANNEL FILTER**
- **Excel Column:** `channel`
- **Logic:** `rule_channel == input_channel OR rule_channel is blank/NaN`
- **Applied:** `channel = "{channel_value}" OR channel = blank`

#### 3️⃣ **BUSINESS TYPE FILTER**
- **Excel Column:** `business_type`
- **Logic:** `rule_business_type == input_business_type OR blank`
- **Applied:** `business_type = "{business_type_value}" OR blank`

#### 4️⃣ **TENURE FILTER**
- **Excel Columns:** `policy_tenure_from`, `policy_tenure_to`
- **Logic:** `policy_tenure_from ≤ input_tenure ≤ policy_tenure_to`
- **Applied:** `tenure = {tenure_value} years must be within range`

#### 5️⃣ **MEMBER TYPE FILTER**
- **Excel Column:** `Member_Type`
- **Logic:** `rule_member_type matches normalized_relationship`
- **Applied:** Member types from payload (normalized: Son/Daughter → Child)

#### 6️⃣ **AGP/RISK CLASS FILTER (Member-Specific)**
- **Excel Column:** `risk_class`
- **Logic:** `rule_risk_class == member_specific_agp`
- **Applied:** Each member matched with their specific AGP classification

#### 7️⃣ **AGE RANGE FILTER (Member-Specific)**
- **Excel Columns:** `age_from`, `age_to`
- **Logic:** `age_from ≤ member_age ≤ age_to`
- **Applied:** Age calculated from DOB for each member

#### 8️⃣ **INCOME RANGE FILTER (Member-Specific)**
- **Excel Columns:** `annual_income_from`, `annual_income_to`
- **Logic:** `income_from ≤ member_income ≤ income_to`
- **Applied:** Annual income from payload for each member

#### 9️⃣ **EMPLOYMENT TYPE FILTER (Member-Specific)**
- **Excel Column:** `insured_occupation`
- **Logic:** `rule_occupation == member_employment_type`
- **Applied:** Employment type (Salaried/Self employed/etc.) for each member

### 📈 **Rule Scoring & Prioritization**
- **Excel Column:** `Rule Score`
- **Base Scores:** 100, 200, 300, etc.
- **State Bonus:** +100 points for state-specific rules
- **Sorting:** Highest score rules get priority

### 🎯 **Coverage Extraction Process**
1. **Filter 240 rules** using all 9 criteria above
2. **Sort by Rule Score** (highest first)
3. **Extract coverage codes** from `Mandatory coverage` and `Optional Coverage` columns
4. **Look up details** from `Cover Codes` sheet
5. **Return expected coverage** for comparison with API response

### 📊 **Filtering Results Summary**
- **Total Rules Checked:** {coverage.get('total_rules_checked', 0)}
- **Matching Rules Found:** {coverage.get('total_matching_rules', 0)}
- **Highest Rule Score:** {coverage.get('highest_rule_score', 'N/A')}
- **Rules with Highest Score:** {coverage.get('rules_with_highest_score', 0)}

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
            # Group rules by member type
            rules_by_member = {}
            for rule in coverage['matched_rules']:
                member_type = rule['member_type']
                if member_type not in rules_by_member:
                    rules_by_member[member_type] = []
                rules_by_member[member_type].append(rule)
            
            # Create separate table for each member type
            for member_type, rules in rules_by_member.items():
                report += f"\n### {member_type}\n\n"
                
                # Table header
                report += "| Rule ID | Score | Occupation Type | AGP | Age Range | Income Range | Tenure | Mandatory Coverages | Optional Coverages |\n"
                report += "|---------|-------|-----------------|-----|-----------|--------------|--------|---------------------|--------------------|\n"
                
                # Table rows for this member type
                for rule in rules:
                    mandatory_codes = [d['code'] for d in rule['mandatory_coverage']['details']]
                    optional_codes = [d['code'] for d in rule['optional_coverage']['details']]
                    
                    report += f"| {rule['rule_id']} | {rule['rule_score']} | {rule['occupation_type']} | {rule['risk_class']} | {rule['age_range']} | {rule['income_range']} | {rule['tenure_range']} | {', '.join(mandatory_codes)} | {', '.join(optional_codes)} |\n"
                
                report += "\n"
        else:
            report += "\n❌ No matching coverage rules found.\n"
        
        # Coverage Comparison Section
        report += """
---

## 🔍 Coverage Comparison: API Response vs Expected Rules

"""
        
        # Build comparison if we have both API response and coverage rules
        if api_response and isinstance(api_response, dict) and coverage.get('success') and coverage.get('matched_rules'):
            inner_data = api_response.get('data', {})
            if isinstance(inner_data, dict):
                quotes = inner_data.get('quotes', [])
                if quotes:
                    quote = quotes[0]
                    addon_covers = quote.get('addonCovers', {})
                    
                    if addon_covers:
                        # Get packages information for ruleId mapping
                        packages = quote.get('packages', {})
                        
                        # Group addon covers by group number and relationship
                        groups = {}
                        for cover_key, cover_data in addon_covers.items():
                            if '_G' in cover_key:
                                group_num = cover_key.split('_G')[1]
                                relationship = cover_data.get('relationship', 'Unknown')
                                
                                # Get ruleId from packages section
                                rule_id = None
                                package_key = f'G{group_num}'
                                if package_key in packages:
                                    rule_id = packages[package_key].get('ruleId')
                                
                                if group_num not in groups:
                                    groups[group_num] = {
                                        'rule_id': rule_id,
                                        'relationship': relationship,
                                        'covers': []
                                    }
                                
                                cover_code = cover_key.split('_')[0] if '_' in cover_key else cover_key
                                groups[group_num]['covers'].append({
                                    'code': cover_code,
                                    'name': cover_data.get('name', 'N/A'),
                                    'is_mandatory': cover_data.get('isMandatory', False),
                                    'opted': cover_data.get('opted', False)
                                })
                        
                        # Create a lookup for matched rules by rule_id
                        rules_lookup = {}
                        for rule in coverage.get('matched_rules', []):
                            rule_id_val = rule['rule_id']
                            # Skip rules with NaN rule_id
                            if pd.isna(rule_id_val):
                                continue
                            rule_id = str(int(rule_id_val))  # Convert to string for comparison
                            rules_lookup[rule_id] = rule
                        
                        # Summary statistics
                        summary_stats = {
                            'total_groups': 0,
                            'perfect_match': 0,
                            'mandatory_issues': 0,
                            'optional_issues': 0,
                            'no_rule_found': 0,
                            'groups_details': []
                        }
                        
                        # Compare each group with its corresponding rule
                        for group_num in sorted(groups.keys(), key=lambda x: int(x)):
                            group_data = groups[group_num]
                            rule_id = str(int(group_data['rule_id'])) if group_data['rule_id'] else None
                            relationship = group_data['relationship']
                            
                            summary_stats['total_groups'] += 1
                            
                            if rule_id and rule_id in rules_lookup:
                                rule = rules_lookup[rule_id]
                                
                                # Get expected coverages from rule
                                expected_mandatory = set([d['code'] for d in rule['mandatory_coverage']['details']])
                                expected_optional = set([d['code'] for d in rule['optional_coverage']['details']])
                                
                                # Get actual coverages from API response
                                actual_mandatory = set([c['code'] for c in group_data['covers'] if c['is_mandatory']])
                                actual_optional = set([c['code'] for c in group_data['covers'] if not c['is_mandatory']])
                                
                                # Calculate matches and mismatches
                                mandatory_match = expected_mandatory & actual_mandatory
                                mandatory_missing = expected_mandatory - actual_mandatory
                                mandatory_extra = actual_mandatory - expected_mandatory
                                
                                optional_match = expected_optional & actual_optional
                                optional_missing = expected_optional - actual_optional
                                optional_extra = actual_optional - expected_optional
                                
                                # Determine overall status
                                mandatory_has_issues = bool(mandatory_missing or mandatory_extra)
                                optional_has_issues = bool(optional_missing or optional_extra)
                                
                                if not mandatory_has_issues and not optional_has_issues:
                                    summary_stats['perfect_match'] += 1
                                    overall_status = '✅ Perfect'
                                elif mandatory_has_issues:
                                    summary_stats['mandatory_issues'] += 1
                                    overall_status = '⚠️ Mandatory Issues'
                                else:
                                    summary_stats['optional_issues'] += 1
                                    overall_status = 'ℹ️ Optional Issues'
                                
                                if not mandatory_missing and not mandatory_extra:
                                    mandatory_status = '✅ Perfect Match'
                                elif mandatory_missing:
                                    mandatory_status = f'⚠️ Missing {len(mandatory_missing)} cover(s)'
                                else:
                                    mandatory_status = f'⚠️ Extra {len(mandatory_extra)} cover(s)'
                                
                                if not optional_missing and not optional_extra:
                                    optional_status = '✅ Perfect Match'
                                elif optional_missing:
                                    optional_status = f'⚠️ Missing {len(optional_missing)} cover(s)'
                                else:
                                    optional_status = f'ℹ️ Extra {len(optional_extra)} cover(s)'
                                
                                # Store summary details
                                summary_stats['groups_details'].append({
                                    'group': f"G{group_num}",
                                    'relationship': relationship,
                                    'rule_id': rule_id,
                                    'status': overall_status,
                                    'mandatory_matched': len(mandatory_match),
                                    'mandatory_missing': len(mandatory_missing),
                                    'mandatory_extra': len(mandatory_extra),
                                    'optional_matched': len(optional_match),
                                    'optional_missing': len(optional_missing),
                                    'optional_extra': len(optional_extra)
                                })
                                
                                report += f"""
### Group {group_num} - {relationship} (Rule ID: {rule_id})

**Mandatory Coverage Comparison:** {mandatory_status}

| Category | Covers | Count |
|----------|--------|-------|
| ✅ Matched | {', '.join(sorted(mandatory_match)) if mandatory_match else 'None'} | {len(mandatory_match)} |
| ❌ Missing in API | {', '.join(sorted(mandatory_missing)) if mandatory_missing else 'None'} | {len(mandatory_missing)} |
| ➕ Extra in API | {', '.join(sorted(mandatory_extra)) if mandatory_extra else 'None'} | {len(mandatory_extra)} |
| 📋 Expected (Rule) | {', '.join(sorted(expected_mandatory)) if expected_mandatory else 'None'} | {len(expected_mandatory)} |
| 📋 Actual (API) | {', '.join(sorted(actual_mandatory)) if actual_mandatory else 'None'} | {len(actual_mandatory)} |

**Optional Coverage Comparison:** {optional_status}

| Category | Covers | Count |
|----------|--------|-------|
| ✅ Matched | {', '.join(sorted(optional_match)) if optional_match else 'None'} | {len(optional_match)} |
| ❌ Missing in API | {', '.join(sorted(optional_missing)) if optional_missing else 'None'} | {len(optional_missing)} |
| ➕ Extra in API | {', '.join(sorted(optional_extra)) if optional_extra else 'None'} | {len(optional_extra)} |
| 📋 Expected (Rule) | {', '.join(sorted(expected_optional)) if expected_optional else 'None'} | {len(expected_optional)} |
| 📋 Actual (API) | {', '.join(sorted(actual_optional)) if actual_optional else 'None'} | {len(actual_optional)} |

"""
                            else:
                                summary_stats['no_rule_found'] += 1
                                summary_stats['groups_details'].append({
                                    'group': f"G{group_num}",
                                    'relationship': relationship,
                                    'rule_id': rule_id or 'N/A',
                                    'status': '❌ No Rule',
                                    'mandatory_matched': 0,
                                    'mandatory_missing': 0,
                                    'mandatory_extra': 0,
                                    'optional_matched': 0,
                                    'optional_missing': 0,
                                    'optional_extra': 0
                                })
                                
                                report += f"""
### Group {group_num} - {relationship} (Rule ID: {rule_id})

⚠️ **No matching rule found in Expected Coverage for Rule ID {rule_id}**

"""
                        
                        # Add Summary Section
                        report += """
---

### 📊 Comparison Summary

"""
                        
                        # Overall statistics
                        report += f"""
**Overall Statistics:**

| Metric | Count | Percentage |
|--------|-------|------------|
| Total Groups Analyzed | {summary_stats['total_groups']} | 100% |
| ✅ Perfect Match | {summary_stats['perfect_match']} | {(summary_stats['perfect_match']/summary_stats['total_groups']*100) if summary_stats['total_groups'] > 0 else 0:.1f}% |
| ⚠️ Mandatory Coverage Issues | {summary_stats['mandatory_issues']} | {(summary_stats['mandatory_issues']/summary_stats['total_groups']*100) if summary_stats['total_groups'] > 0 else 0:.1f}% |
| ℹ️ Optional Coverage Issues | {summary_stats['optional_issues']} | {(summary_stats['optional_issues']/summary_stats['total_groups']*100) if summary_stats['total_groups'] > 0 else 0:.1f}% |
| ❌ No Rule Found | {summary_stats['no_rule_found']} | {(summary_stats['no_rule_found']/summary_stats['total_groups']*100) if summary_stats['total_groups'] > 0 else 0:.1f}% |

**Detailed Group Status:**

| Group | Relationship | Rule ID | Status | Mandatory (✅/❌/➕) | Optional (✅/❌/➕) |
|-------|--------------|---------|--------|---------------------|-------------------|
"""
                        
                        for detail in summary_stats['groups_details']:
                            mand_str = f"{detail['mandatory_matched']}/{detail['mandatory_missing']}/{detail['mandatory_extra']}"
                            opt_str = f"{detail['optional_matched']}/{detail['optional_missing']}/{detail['optional_extra']}"
                            report += f"| {detail['group']} | {detail['relationship']} | {detail['rule_id']} | {detail['status']} | {mand_str} | {opt_str} |\n"
                        
                        report += "\n"
        else:
            report += "\n⚠️ Comparison not available - missing API response or coverage rules.\n"
        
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
| `05_detailed_report.md` | This markdown report |
| `06_detailed_report.xlsx` | Excel report with all details |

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
                    "address": {
                        "pincode": "400042"
                    },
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
        
        # Step 5: Generate Markdown Report
        self.step5_generate_markdown_report(payload, api_response)
        
        # Step 6: Generate Excel Report
        excel_path = self.step6_generate_excel_report(payload, api_response)
        
        # Final summary
        print("\n" + "="*60)
        print("🏁 WORKFLOW COMPLETED")
        print("="*60)
        print(f"📁 Results: {self.session_folder}")
        print(f"📝 Markdown Report: {self.session_folder}/05_detailed_report.md")
        print(f"📊 Excel Report: {excel_path}")
        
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