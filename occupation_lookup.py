#!/usr/bin/env python3
"""
Simple Occupation Lookup Utility
Quick tool to look up occupations and their AGP classifications
"""

import sys
from occupation_mapper import OccupationMapper

def interactive_lookup():
    """Interactive occupation lookup"""
    
    mapper = OccupationMapper()
    
    print("=" * 60)
    print("🔍 TATA AIG Occupation Lookup Tool")
    print("=" * 60)
    print("Enter occupation names to get AGP classifications")
    print("Type 'quit' or 'exit' to stop")
    print("-" * 60)
    
    while True:
        try:
            occupation = input("\n🎯 Enter occupation: ").strip()
            
            if occupation.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            
            if not occupation:
                print("❌ Please enter a valid occupation")
                continue
            
            print(f"\n🔍 Looking up: '{occupation}'")
            print("-" * 40)
            
            result = mapper.map_occupation(occupation)
            
            if result['success']:
                primary = result['primary_match']
                print(f"✅ Match found!")
                print(f"   📝 Occupation: {primary['matched_occupation']}")
                print(f"   🎯 AGP 2.0: {primary['agp_classification']}")
                print(f"   📊 Confidence: {primary['confidence']}%")
                print(f"   🔧 Method: {primary['match_type']}")
                
                if 'alternative_matches' in result and result['alternative_matches']:
                    print(f"\n🔄 Alternative matches:")
                    for i, alt in enumerate(result['alternative_matches'][:3], 1):
                        print(f"   {i}. {alt['matched_occupation']} (AGP: {alt['agp_classification']}, {alt['confidence']}%)")
            
            else:
                print(f"❌ No match found: {result['error']}")
                if 'suggestions' in result and result['suggestions']:
                    print(f"💡 Did you mean:")
                    for i, suggestion in enumerate(result['suggestions'][:5], 1):
                        print(f"   {i}. {suggestion}")
        
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"💥 Error: {str(e)}")

def batch_lookup(occupations):
    """Batch lookup for multiple occupations"""
    
    mapper = OccupationMapper()
    
    print("=" * 60)
    print("📊 Batch Occupation Lookup Results")
    print("=" * 60)
    
    results = []
    
    for i, occupation in enumerate(occupations, 1):
        print(f"\n{i}. Looking up: '{occupation}'")
        print("-" * 40)
        
        result = mapper.map_occupation(occupation, include_alternatives=False)
        
        if result['success']:
            primary = result['primary_match']
            print(f"   ✅ {primary['matched_occupation']} → AGP {primary['agp_classification']} ({primary['confidence']}%)")
            
            results.append({
                'input': occupation,
                'matched': primary['matched_occupation'],
                'agp': primary['agp_classification'],
                'confidence': primary['confidence']
            })
        else:
            print(f"   ❌ No match found")
            results.append({
                'input': occupation,
                'matched': None,
                'agp': None,
                'confidence': 0
            })
    
    # Summary table
    print(f"\n📋 Summary Table:")
    print("-" * 80)
    print(f"{'Input Occupation':<25} {'Matched Occupation':<30} {'AGP':<5} {'Conf%':<5}")
    print("-" * 80)
    
    for result in results:
        input_occ = result['input'][:24]
        matched_occ = (result['matched'] or 'No match')[:29]
        agp = result['agp'] or 'N/A'
        conf = result['confidence']
        
        print(f"{input_occ:<25} {matched_occ:<30} {agp:<5} {conf:<5}")

def main():
    """Main function"""
    
    if len(sys.argv) > 1:
        # Batch mode - occupations provided as arguments
        occupations = sys.argv[1:]
        batch_lookup(occupations)
    else:
        # Interactive mode
        interactive_lookup()

if __name__ == "__main__":
    main()