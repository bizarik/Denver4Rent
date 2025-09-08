#!/usr/bin/env python3
"""
Test script for real scrapers
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import UserPreferences
from scrapers.craigslist_scraper import CraigslistScraper
from scrapers.redfin_scraper import RedfinScraper
from scrapers.zillow_scraper import ZillowScraper

def test_scrapers():
    """Test each scraper individually"""
    
    # Create test preferences
    preferences = UserPreferences(
        price_min=1500,
        price_max=3000,
        bedrooms_min=2,
        bathrooms_min=1.0,
        max_rail_distance_miles=5.0,
        preferred_rail_lines=['D', 'E', 'F'],
        property_type='house',
        pet_friendly=None,
        furnished=None
    )
    
    print("🧪 Testing Real Scrapers")
    print("=" * 50)
    
    # Test Craigslist scraper
    print("\n🔍 Testing Craigslist Scraper...")
    try:
        with CraigslistScraper(headless=True) as scraper:
            properties = scraper.scrape_listings(preferences, max_results=5)
            print(f"✅ Craigslist: Found {len(properties)} properties")
            if properties:
                for i, prop in enumerate(properties[:3]):
                    print(f"   {i+1}. {prop.title[:40]}... - ${prop.price}/month")
    except Exception as e:
        print(f"❌ Craigslist failed: {e}")
    
    # Test Redfin scraper
    print("\n🔍 Testing Redfin Scraper...")
    try:
        with RedfinScraper(headless=True) as scraper:
            properties = scraper.scrape_listings(preferences, max_results=5)
            print(f"✅ Redfin: Found {len(properties)} properties")
            if properties:
                for i, prop in enumerate(properties[:3]):
                    print(f"   {i+1}. {prop.title[:40]}... - ${prop.price}/month")
    except Exception as e:
        print(f"❌ Redfin failed: {e}")
    
    # Test Zillow scraper
    print("\n🔍 Testing Zillow Scraper...")
    try:
        with ZillowScraper(headless=True) as scraper:
            properties = scraper.scrape_listings(preferences, max_results=5)
            print(f"✅ Zillow: Found {len(properties)} properties")
            if properties:
                for i, prop in enumerate(properties[:3]):
                    print(f"   {i+1}. {prop.title[:40]}... - ${prop.price}/month")
    except Exception as e:
        print(f"❌ Zillow failed: {e}")
    
    print("\n" + "=" * 50)
    print("🎯 Testing Complete!")

if __name__ == "__main__":
    test_scrapers()
