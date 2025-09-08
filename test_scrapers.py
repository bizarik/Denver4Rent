#!/usr/bin/env python3
"""
Test script to debug the scrapers
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import UserPreferences
from scrapers.craigslist_scraper import CraigslistScraper
from scrapers.zillow_scraper import ZillowScraper
from scrapers.redfin_scraper import RedfinScraper

def test_scrapers():
    """Test each scraper individually"""
    
    # Create test preferences
    preferences = UserPreferences(
        price_min=1000,
        price_max=3000,
        bedrooms_min=2,
        bathrooms_min=1,
        property_type="house"
    )
    
    print("Testing scrapers with preferences:", preferences)
    print("=" * 50)
    
    # Test Craigslist scraper
    print("\nTesting Craigslist scraper...")
    try:
        craigslist = CraigslistScraper(headless=True)
        properties = craigslist.scrape_listings(preferences, max_results=5)
        print(f"Craigslist found {len(properties)} properties")
        for i, prop in enumerate(properties[:3]):
            print(f"  {i+1}. {prop.title} - ${prop.price}/month - {prop.bedrooms}BR/{prop.bathrooms}BA")
    except Exception as e:
        print(f"Craigslist error: {e}")
    
    # Test Zillow scraper
    print("\nTesting Zillow scraper...")
    try:
        zillow = ZillowScraper(headless=True)
        properties = zillow.scrape_listings(preferences, max_results=5)
        print(f"Zillow found {len(properties)} properties")
        for i, prop in enumerate(properties[:3]):
            print(f"  {i+1}. {prop.title} - ${prop.price}/month - {prop.bedrooms}BR/{prop.bathrooms}BA")
    except Exception as e:
        print(f"Zillow error: {e}")
    
    # Test Redfin scraper
    print("\nTesting Redfin scraper...")
    try:
        redfin = RedfinScraper(headless=True)
        properties = redfin.scrape_listings(preferences, max_results=5)
        print(f"Redfin found {len(properties)} properties")
        for i, prop in enumerate(properties[:3]):
            print(f"  {i+1}. {prop.title} - ${prop.price}/month - {prop.bedrooms}BR/{prop.bathrooms}BA")
    except Exception as e:
        print(f"Redfin error: {e}")

if __name__ == "__main__":
    test_scrapers()
