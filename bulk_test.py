#!/usr/bin/env python3
"""
Bulk Testing Script for TATA AIG API Workflow
Reads multiple test payloads from a JSON file and runs them with different states
"""

import json
import os
from datetime import datetime
from complete_workflow import CompleteWorkflow
import pandas as pd


class BulkTester:
    def __init__(self, test_file):
        """Initialize bulk tester with test file"""
        self.test_file = test_file
        self.test_data = None
        self.results = []
        self.bulk_folder = None
        
    def load_test_data(self):
        """Load test data from JSON file"""
        print(f"📂 Loading test data from: {self.test_file}")
        
        try:
            with open(self.test_file, 'r') as f:
                self.test_data = json.load(f)
            
            test_count = len(self.test_data.get('tests', []))
            print(f"✅ Loaded {test_count} test case(s)")
            return True
            
        except FileNotFoundError:
            print(f"❌ File not found: {self.test_file}")
            return False
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON: {e}")
            return False
        except Exception as e:
            print(f"❌ Error loading file: {e}")
            return False
    
    def create_bulk_folder(self):
        """Create folder for bulk test results"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.bulk_folder = f"api_results/bulk_test_{timestamp}"
        os.makedirs(self.bulk_folder, exist_ok=True)
        print(f"📁 Bulk test folder: {self.bulk_folder}")
    
    def run_tests(self):
        """Run all test cases"""
        if not self.test_data:
            print("❌ No test data loaded")
            return False
        
        self.create_bulk_folder()
        
        tests = self.test_data.get('tests', [])
        total_tests = len(tests)
        
        print(f"\n{'='*60}")
        print(f"🚀 Starting Bulk Test Run - {total_tests} test(s)")
        print(f"{'='*60}\n")
        
        for idx, test_case in enumerate(tests, 1):
            test_name = test_case.get('name', f'Test_{idx}')
            state = test_case.get('state', None)
            payload = test_case.get('payload', {})
            
            print(f"\n{'='*60}")
            print(f"🧪 Test {idx}/{total_tests}: {test_name}")
            if state:
                print(f"📍 State: {state}")
            print(f"{'='*60}\n")
            
            try:
                # Run workflow for this test case
                workflow = CompleteWorkflow(state=state)
                success = workflow.run(payload)
                
                # Collect results
                result = {
                    'test_number': idx,
                    'test_name': test_name,
                    'state': state or 'Any',
                    'success': success,
                    'session_folder': workflow.session_folder,
                    'api_status': workflow.workflow_data.get('api', {}).get('status'),
                    'response_time': workflow.workflow_data.get('api', {}).get('response_time'),
                    'primary_agp': workflow.workflow_data.get('primary_agp'),
                    'matching_rules': workflow.workflow_data.get('coverage_matching', {}).get('total_matching_rules', 0),
                    'total_rules_checked': workflow.workflow_data.get('coverage_matching', {}).get('total_rules_checked', 0),
                    'highest_rule_score': workflow.workflow_data.get('coverage_matching', {}).get('highest_rule_score'),
                    'member_count': len(payload.get('memberDetails', [])),
                    'timestamp': datetime.now().isoformat()
                }
                
                self.results.append(result)
                
                if success:
                    print(f"\n✅ Test {idx} completed successfully")
                else:
                    print(f"\n⚠️ Test {idx} completed with issues")
                    
            except Exception as e:
                print(f"\n❌ Test {idx} failed with error: {e}")
                self.results.append({
                    'test_number': idx,
                    'test_name': test_name,
                    'state': state or 'Any',
                    'success': False,
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                })
        
        # Generate summary report
        self.generate_summary_report()
        
        return True
    
    def generate_summary_report(self):
        """Generate consolidated summary report"""
        print(f"\n{'='*60}")
        print("📊 Generating Summary Report")
        print(f"{'='*60}\n")
        
        # Save results as JSON
        results_file = os.path.join(self.bulk_folder, "bulk_test_results.json")
        with open(results_file, 'w') as f:
            json.dump({
                'test_file': self.test_file,
                'total_tests': len(self.results),
                'timestamp': datetime.now().isoformat(),
                'results': self.results
            }, f, indent=2)
        
        print(f"✅ JSON results saved: {results_file}")
        
        # Generate Excel summary
        self.generate_excel_summary()
        
        # Generate markdown summary
        self.generate_markdown_summary()
        
        # Print console summary
        self.print_console_summary()
    
    def generate_excel_summary(self):
        """Generate Excel summary report"""
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment
            from openpyxl.utils import get_column_letter
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Bulk Test Summary"
            
            # Title
            ws['A1'] = 'Bulk Test Summary Report'
            ws['A1'].font = Font(size=16, bold=True)
            ws.merge_cells('A1:L1')
            
            # Metadata
            ws['A2'] = f"Test File: {self.test_file}"
            ws['A3'] = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            ws['A4'] = f"Total Tests: {len(self.results)}"
            
            # Headers
            row = 6
            headers = ['Test #', 'Test Name', 'State', 'Status', 'API Status', 'Response Time (s)', 
                      'Primary AGP', 'Matching Rules', 'Total Rules', 'Highest Score', 'Members', 'Session Folder']
            
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=row, column=col)
                cell.value = header
                cell.font = Font(bold=True, color='FFFFFF')
                cell.fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
                cell.alignment = Alignment(horizontal='center')
            
            # Data rows
            row += 1
            for result in self.results:
                ws.cell(row=row, column=1).value = result.get('test_number')
                ws.cell(row=row, column=2).value = result.get('test_name')
                ws.cell(row=row, column=3).value = result.get('state', 'Any')
                ws.cell(row=row, column=4).value = '✅ Success' if result.get('success') else '❌ Failed'
                ws.cell(row=row, column=5).value = result.get('api_status', 'N/A')
                ws.cell(row=row, column=6).value = result.get('response_time', 'N/A')
                ws.cell(row=row, column=7).value = result.get('primary_agp', 'N/A')
                ws.cell(row=row, column=8).value = result.get('matching_rules', 0)
                ws.cell(row=row, column=9).value = result.get('total_rules_checked', 0)
                ws.cell(row=row, column=10).value = result.get('highest_rule_score', 'N/A')
                ws.cell(row=row, column=11).value = result.get('member_count', 0)
                ws.cell(row=row, column=12).value = result.get('session_folder', 'N/A')
                
                # Color code status
                status_cell = ws.cell(row=row, column=4)
                if result.get('success'):
                    status_cell.fill = PatternFill(start_color='90EE90', end_color='90EE90', fill_type='solid')
                else:
                    status_cell.fill = PatternFill(start_color='FFB6C1', end_color='FFB6C1', fill_type='solid')
                
                row += 1
            
            # Auto-size columns
            for col in range(1, 13):
                ws.column_dimensions[get_column_letter(col)].width = 18
            
            # Save Excel file
            excel_file = os.path.join(self.bulk_folder, "bulk_test_summary.xlsx")
            wb.save(excel_file)
            print(f"✅ Excel summary saved: {excel_file}")
            
        except Exception as e:
            print(f"⚠️ Could not generate Excel summary: {e}")
    
    def generate_markdown_summary(self):
        """Generate markdown summary report"""
        try:
            report = f"""# Bulk Test Summary Report

**Test File:** {self.test_file}  
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Total Tests:** {len(self.results)}  
**Bulk Folder:** {self.bulk_folder}

---

## Test Results

| Test # | Test Name | State | Status | API Status | Response Time | Primary AGP | Matching Rules | Total Rules | Highest Score | Members |
|--------|-----------|-------|--------|------------|---------------|-------------|----------------|-------------|---------------|---------|
"""
            
            for result in self.results:
                status = '✅ Success' if result.get('success') else '❌ Failed'
                report += f"| {result.get('test_number')} | {result.get('test_name')} | {result.get('state', 'Any')} | {status} | "
                report += f"{result.get('api_status', 'N/A')} | {result.get('response_time', 'N/A')} | "
                report += f"{result.get('primary_agp', 'N/A')} | {result.get('matching_rules', 0)} | "
                report += f"{result.get('total_rules_checked', 0)} | {result.get('highest_rule_score', 'N/A')} | "
                report += f"{result.get('member_count', 0)} |\n"
            
            report += """
---

## Summary Statistics

"""
            
            # Calculate statistics
            total = len(self.results)
            successful = sum(1 for r in self.results if r.get('success'))
            failed = total - successful
            
            report += f"""
| Metric | Value |
|--------|-------|
| Total Tests | {total} |
| Successful | {successful} ({(successful/total*100) if total > 0 else 0:.1f}%) |
| Failed | {failed} ({(failed/total*100) if total > 0 else 0:.1f}%) |

---

## Individual Test Sessions

"""
            
            for result in self.results:
                report += f"""
### Test {result.get('test_number')}: {result.get('test_name')}

- **State:** {result.get('state', 'Any')}
- **Status:** {'✅ Success' if result.get('success') else '❌ Failed'}
- **Session Folder:** `{result.get('session_folder', 'N/A')}`
- **API Status:** {result.get('api_status', 'N/A')}
- **Response Time:** {result.get('response_time', 'N/A')}s
- **Primary AGP:** {result.get('primary_agp', 'N/A')}
- **Matching Rules:** {result.get('matching_rules', 0)}/{result.get('total_rules_checked', 0)}
- **Highest Rule Score:** {result.get('highest_rule_score', 'N/A')}

"""
            
            report += f"""
---

*Generated by Bulk Test System*  
*Bulk Folder: {self.bulk_folder}*
"""
            
            # Save markdown file
            md_file = os.path.join(self.bulk_folder, "bulk_test_summary.md")
            with open(md_file, 'w') as f:
                f.write(report)
            
            print(f"✅ Markdown summary saved: {md_file}")
            
        except Exception as e:
            print(f"⚠️ Could not generate Markdown summary: {e}")
    
    def print_console_summary(self):
        """Print summary to console"""
        print(f"\n{'='*60}")
        print("📊 BULK TEST SUMMARY")
        print(f"{'='*60}\n")
        
        total = len(self.results)
        successful = sum(1 for r in self.results if r.get('success'))
        failed = total - successful
        
        print(f"Total Tests: {total}")
        print(f"✅ Successful: {successful} ({(successful/total*100) if total > 0 else 0:.1f}%)")
        print(f"❌ Failed: {failed} ({(failed/total*100) if total > 0 else 0:.1f}%)")
        print(f"\n📁 Results folder: {self.bulk_folder}")
        print(f"📝 Summary files:")
        print(f"   - bulk_test_results.json")
        print(f"   - bulk_test_summary.xlsx")
        print(f"   - bulk_test_summary.md")
        print(f"\n{'='*60}\n")


def main():
    import sys
    
    # Check for test file argument
    if len(sys.argv) > 1:
        test_file = sys.argv[1]
    else:
        test_file = input("Enter test file path (e.g., test_payloads.json): ").strip()
        if not test_file:
            print("❌ No test file provided")
            return
    
    # Run bulk tests
    tester = BulkTester(test_file)
    
    if tester.load_test_data():
        tester.run_tests()
    else:
        print("❌ Failed to load test data")


if __name__ == "__main__":
    main()
