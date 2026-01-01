#!/usr/bin/env python3
"""
Occupation Mapper for TATA AIG API
Maps input occupations to Nature of Occupation and AGP 2.0 classification
"""

import pandas as pd
import re
from difflib import SequenceMatcher
from fuzzywuzzy import fuzz
import json

class OccupationMapper:
    def __init__(self, excel_path="/Users/nbhagat3/python /Occupation Master 1.xlsx"):
        """Initialize the occupation mapper with Excel data"""
        self.excel_path = excel_path
        self.occupation_data = None
        self.load_occupation_data()
    
    def load_occupation_data(self):
        """Load occupation data from Excel file"""
        try:
            print("📊 Loading occupation master data...")
            df = pd.read_excel(self.excel_path, sheet_name='AGP 2.0')
            
            # Clean and prepare data
            df['Nature of occupation'] = df['Nature of occupation'].str.strip()
            df['AGP 2.0'] = df['AGP 2.0'].str.strip()
            
            # Create lookup dictionary
            self.occupation_data = df.set_index('Nature of occupation')['AGP 2.0'].to_dict()
            
            # Create normalized lookup for better matching
            self.normalized_lookup = {}
            for occupation, agp in self.occupation_data.items():
                normalized = self.normalize_occupation(occupation)
                self.normalized_lookup[normalized] = {
                    'original': occupation,
                    'agp': agp
                }
            
            print(f"✅ Loaded {len(self.occupation_data)} occupations")
            
            # Show AGP distribution
            agp_counts = df['AGP 2.0'].value_counts().sort_index()
            print("📊 AGP Distribution:")
            for agp, count in agp_counts.items():
                print(f"   {agp}: {count} occupations")
            
        except Exception as e:
            print(f"❌ Error loading occupation data: {str(e)}")
            self.occupation_data = {}
            self.normalized_lookup = {}
    
    def normalize_occupation(self, occupation):
        """Normalize occupation string for better matching"""
        if not occupation:
            return ""
        
        # Convert to lowercase and remove extra spaces
        normalized = occupation.lower().strip()
        
        # Remove special characters and extra spaces
        normalized = re.sub(r'[^\w\s]', ' ', normalized)
        normalized = re.sub(r'\s+', ' ', normalized)
        
        return normalized
    
    def find_exact_match(self, input_occupation):
        """Find exact match in occupation data"""
        normalized_input = self.normalize_occupation(input_occupation)
        
        if normalized_input in self.normalized_lookup:
            match_data = self.normalized_lookup[normalized_input]
            return {
                'match_type': 'exact',
                'confidence': 100,
                'matched_occupation': match_data['original'],
                'agp_classification': match_data['agp'],
                'input_occupation': input_occupation
            }
        
        return None
    
    def find_fuzzy_matches(self, input_occupation, threshold=80, max_results=5):
        """Find fuzzy matches using string similarity"""
        normalized_input = self.normalize_occupation(input_occupation)
        matches = []
        
        for normalized_occ, data in self.normalized_lookup.items():
            # Calculate similarity using different methods
            ratio = fuzz.ratio(normalized_input, normalized_occ)
            partial_ratio = fuzz.partial_ratio(normalized_input, normalized_occ)
            token_sort_ratio = fuzz.token_sort_ratio(normalized_input, normalized_occ)
            
            # Use the highest score
            confidence = max(ratio, partial_ratio, token_sort_ratio)
            
            if confidence >= threshold:
                matches.append({
                    'match_type': 'fuzzy',
                    'confidence': confidence,
                    'matched_occupation': data['original'],
                    'agp_classification': data['agp'],
                    'input_occupation': input_occupation
                })
        
        # Sort by confidence and return top matches
        matches.sort(key=lambda x: x['confidence'], reverse=True)
        return matches[:max_results]
    
    def find_keyword_matches(self, input_occupation, threshold=60, max_results=5):
        """Find matches based on keywords"""
        normalized_input = self.normalize_occupation(input_occupation)
        input_words = set(normalized_input.split())
        matches = []
        
        for normalized_occ, data in self.normalized_lookup.items():
            occ_words = set(normalized_occ.split())
            
            # Calculate word overlap
            common_words = input_words.intersection(occ_words)
            if common_words:
                # Calculate confidence based on word overlap
                confidence = (len(common_words) / max(len(input_words), len(occ_words))) * 100
                
                if confidence >= threshold:
                    matches.append({
                        'match_type': 'keyword',
                        'confidence': round(confidence, 1),
                        'matched_occupation': data['original'],
                        'agp_classification': data['agp'],
                        'input_occupation': input_occupation,
                        'common_keywords': list(common_words)
                    })
        
        # Sort by confidence
        matches.sort(key=lambda x: x['confidence'], reverse=True)
        return matches[:max_results]
    
    def map_occupation(self, input_occupation, include_alternatives=True):
        """Main method to map input occupation to AGP classification"""
        
        if not input_occupation or not isinstance(input_occupation, str):
            return {
                'success': False,
                'error': 'Invalid input occupation',
                'input_occupation': input_occupation
            }
        
        print(f"🔍 Mapping occupation: '{input_occupation}'")
        
        # Try exact match first
        exact_match = self.find_exact_match(input_occupation)
        if exact_match:
            result = {
                'success': True,
                'primary_match': exact_match,
                'input_occupation': input_occupation
            }
            
            if include_alternatives:
                # Get some fuzzy matches as alternatives
                fuzzy_matches = self.find_fuzzy_matches(input_occupation, threshold=70, max_results=3)
                result['alternative_matches'] = [m for m in fuzzy_matches if m['confidence'] < 100]
            
            return result
        
        # Try fuzzy matching
        fuzzy_matches = self.find_fuzzy_matches(input_occupation, threshold=70)
        
        if fuzzy_matches:
            result = {
                'success': True,
                'primary_match': fuzzy_matches[0],
                'input_occupation': input_occupation
            }
            
            if include_alternatives and len(fuzzy_matches) > 1:
                result['alternative_matches'] = fuzzy_matches[1:]
            
            return result
        
        # Try keyword matching as last resort
        keyword_matches = self.find_keyword_matches(input_occupation, threshold=50)
        
        if keyword_matches:
            return {
                'success': True,
                'primary_match': keyword_matches[0],
                'alternative_matches': keyword_matches[1:] if len(keyword_matches) > 1 else [],
                'input_occupation': input_occupation,
                'note': 'Match based on keywords - please verify'
            }
        
        # No matches found
        return {
            'success': False,
            'error': 'No matching occupation found',
            'input_occupation': input_occupation,
            'suggestions': self.get_suggestions(input_occupation)
        }
    
    def get_suggestions(self, input_occupation, max_suggestions=5):
        """Get suggestions for unmatched occupations"""
        # Get top fuzzy matches with lower threshold
        suggestions = self.find_fuzzy_matches(input_occupation, threshold=40, max_results=max_suggestions)
        return [s['matched_occupation'] for s in suggestions]
    
    def get_agp_info(self):
        """Get information about AGP classifications"""
        if not self.occupation_data:
            return {}
        
        df = pd.read_excel(self.excel_path, sheet_name='AGP 2.0')
        agp_counts = df['AGP 2.0'].value_counts().sort_index()
        
        return {
            'total_occupations': len(self.occupation_data),
            'agp_distribution': agp_counts.to_dict(),
            'agp_classifications': list(agp_counts.index)
        }

def test_occupation_mapper():
    """Test the occupation mapper with sample data"""
    
    mapper = OccupationMapper()
    
    # Test occupations from the API payload
    test_occupations = [
        "Accountant",
        "Agricultural Engineer", 
        "Air Traffic Controller",
        "Software Engineer",  # This might not be exact match
        "Doctor",  # This might need fuzzy matching
        "Teacher",  # Common occupation
        "Invalid Occupation"  # This should fail
    ]
    
    print("\n" + "="*60)
    print("🧪 Testing Occupation Mapper")
    print("="*60)
    
    for occupation in test_occupations:
        print(f"\n🔍 Testing: '{occupation}'")
        print("-" * 40)
        
        result = mapper.map_occupation(occupation)
        
        if result['success']:
            primary = result['primary_match']
            print(f"✅ Match found!")
            print(f"   📝 Matched: {primary['matched_occupation']}")
            print(f"   🎯 AGP 2.0: {primary['agp_classification']}")
            print(f"   📊 Confidence: {primary['confidence']}%")
            print(f"   🔧 Method: {primary['match_type']}")
            
            if 'alternative_matches' in result and result['alternative_matches']:
                print(f"   🔄 Alternatives: {len(result['alternative_matches'])} found")
                for alt in result['alternative_matches'][:2]:  # Show top 2
                    print(f"      - {alt['matched_occupation']} (AGP: {alt['agp_classification']}, {alt['confidence']}%)")
        else:
            print(f"❌ No match found: {result['error']}")
            if 'suggestions' in result and result['suggestions']:
                print(f"   💡 Suggestions: {', '.join(result['suggestions'][:3])}")
    
    # Show AGP info
    print(f"\n📊 AGP Classification Info:")
    agp_info = mapper.get_agp_info()
    print(f"   Total occupations: {agp_info['total_occupations']}")
    print(f"   AGP classes: {agp_info['agp_classifications']}")

if __name__ == "__main__":
    test_occupation_mapper()