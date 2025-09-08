#!/usr/bin/env python3
"""
Test the mock scraper
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import UserPreferences
from scrapers.mock_scraper import MockScraper

def test_mock_scraper():
    """Test the mock scraper"""
    
    # Create test preferences
    preferences = UserPreferences(
        price_min=1000,
        price_max=3000,
        bedrooms_min=2,
        bathrooms_min=1,
        property_type="house"
    )
    
    print("Testing mock scraper with preferences:", preferences)
    print("=" * 50)
    
    try:
        mock = MockScraper()
        properties = mock.scrape_listings(preferences, max_results=10)
        print(f"Mock scraper found {len(properties)} properties")
        
        for i, prop in enumerate(properties):
            print(f"  {i+1}. {prop.title}")
            print(f"      Address: {prop.address}, {prop.city}, {prop.state} {prop.zip_code}")
            print(f"      Price: ${prop.price}/month")
            print(f"      Bedrooms: {prop.bedrooms}, Bathrooms: {prop.bathrooms}")
            print(f"      Type: {prop.property_type}")
            if prop.nearest_rail_station:
                print(f"      Near rail: {prop.nearest_rail_station} ({prop.distance_to_rail_miles:.1f} miles)")
            print()
            
    except Exception as e:
        print(f"Mock scraper error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_mock_scraper()
