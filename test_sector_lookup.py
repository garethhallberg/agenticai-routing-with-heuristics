#!/usr/bin/env python3
"""
Test script to demonstrate the dynamic sector lookup functionality.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from company_lookup import get_company_sector, get_company_ticker

def test_sector_lookup():
    """Test the optimized sector lookup for various companies."""
    
    import time
    
    test_companies = [
        "Apple",              # Fast fallback
        "Microsoft",          # Fast fallback
        "Tesla",              # Fast fallback
        "Ford",               # Fast fallback
        "ExxonMobil",         # Fast fallback
        "JPMorgan",           # Fast fallback
        "Pfizer",             # Fast fallback
        "Meta",               # Fast fallback
        "Amazon",             # Fast fallback
        "Netflix",            # Fast fallback
        "Johnson & Johnson",  # Fast fallback
        "General Motors",     # Fast fallback
        "Berkshire Hathaway", # API lookup (not in fast fallback)
        "Palantir",           # API lookup (not in fast fallback)
        "Snowflake",          # API lookup (not in fast fallback)
    ]
    
    print("🧪 Testing Optimized Ticker & Sector Lookup")
    print("=" * 70)
    print(f"{'Company':<20} | {'Ticker':<8} | {'Sector':<25} | {'Speed':<8}")
    print("-" * 70)
    
    fast_lookups = 0
    api_lookups = 0
    total_time = 0
    
    for company in test_companies:
        start_time = time.time()
        ticker = get_company_ticker(company)
        sector = get_company_sector(company)
        end_time = time.time()
        
        lookup_time = end_time - start_time
        total_time += lookup_time
        
        ticker_display = ticker if ticker else "N/A"
        sector_display = sector if sector else "Unknown"
        
        # Determine if it was a fast lookup or API lookup
        if lookup_time < 0.01:  # Less than 10ms = fast fallback
            speed_indicator = "⚡ FAST"
            fast_lookups += 1
        else:
            speed_indicator = "🌐 API"
            api_lookups += 1
        
        print(f"{company:<20} | {ticker_display:<8} | {sector_display:<25} | {speed_indicator:<8}")
    
    print("=" * 70)
    print(f"📊 Performance Summary:")
    print(f"   ⚡ Fast lookups: {fast_lookups} companies")
    print(f"   🌐 API lookups: {api_lookups} companies")
    print(f"   ⏱️  Total time: {total_time:.2f} seconds")
    print(f"   📈 Average time: {total_time/len(test_companies):.3f} seconds per company")
    print("=" * 70)
    print("✅ Optimized ticker & sector lookup test completed!")
    print("\n💡 Fast lookups use pre-mapped data (no API calls)")
    print("   API lookups are only used for unknown companies.")

if __name__ == "__main__":
    test_sector_lookup()
