#!/usr/bin/env python3
"""
Test script to examine Redfin HTML structure
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import requests
from fake_useragent import UserAgent
from bs4 import BeautifulSoup
import re

def test_redfin_structure():
    ua = UserAgent()
    headers = {
        'User-Agent': ua.random,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
    
    url = "https://www.redfin.com/city/5155/CO/Denver/rentals/filter/property-type=house"
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        print(f"Status: {response.status_code}")
        print(f"Content length: {len(response.text)}")
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Look for different possible listing selectors
        print("\nLooking for listings...")
        
        # Try the current selectors
        homecard_containers = soup.find_all('div', class_='HomeCardContainer')
        print(f"Found {len(homecard_containers)} listings with 'HomeCardContainer' class")
        
        homecard_v2 = soup.find_all('div', class_='homecardV2')
        print(f"Found {len(homecard_v2)} listings with 'homecardV2' class")
        
        # Look for any elements that might contain listings
        all_divs = soup.find_all('div')
        print(f"Total <div> elements: {len(all_divs)}")
        
        # Look for any elements with 'card' in class name
        card_elements = soup.find_all(class_=lambda x: x and 'card' in x)
        print(f"Elements with 'card' in class name: {len(card_elements)}")
        
        # Look for any elements with 'home' in class name
        home_elements = soup.find_all(class_=lambda x: x and 'home' in x)
        print(f"Elements with 'home' in class name: {len(home_elements)}")
        
        # Show first few class names
        if home_elements:
            print("\nFirst few 'home' class names:")
            for i, elem in enumerate(home_elements[:10]):
                print(f"  {i+1}. {elem.get('class', [])}")
        
        # Look for any links that might be listings
        links = soup.find_all('a', href=True)
        listing_links = [link for link in links if '/home/' in link.get('href', '')]
        print(f"\nLinks containing '/home/': {len(listing_links)}")
        
        if listing_links:
            print("First few listing links:")
            for i, link in enumerate(listing_links[:5]):
                print(f"  {i+1}. {link.get('href')} - {link.get_text(strip=True)[:100]}")
        
        # Look for any price elements
        price_elements = soup.find_all(string=lambda text: text and '$' in text)
        print(f"\nElements containing '$': {len(price_elements)}")
        
        if price_elements:
            print("First few price elements:")
            for i, price in enumerate(price_elements[:5]):
                print(f"  {i+1}. {price.strip()}")
        
        # NEW: Examine the structure of HomeCardContainer elements
        if homecard_containers:
            print(f"\n=== EXAMINING HomeCardContainer STRUCTURE ===")
            print(f"Examining first 3 HomeCardContainer elements in detail...")
            
            for i, container in enumerate(homecard_containers[:3]):
                print(f"\n--- Container {i+1} ---")
                
                # Look for address/title
                address_elements = container.find_all('a', href=True)
                print(f"  Address links: {len(address_elements)}")
                for addr_elem in address_elements:
                    href = addr_elem.get('href', '')
                    text = addr_elem.get_text(strip=True)
                    if '/home/' in href:
                        print(f"    Listing link: {href}")
                        print(f"    Address text: {text}")
                
                # Look for price
                price_elements = container.find_all(string=lambda text: text and '$' in text)
                print(f"  Price elements: {len(price_elements)}")
                for price_elem in price_elements:
                    print(f"    Price: {price_elem.strip()}")
                
                # Look for bedrooms/bathrooms
                bed_bath_elements = container.find_all(string=lambda text: text and any(word in text.lower() for word in ['br', 'bed', 'bath', 'ba']))
                print(f"  Bed/Bath elements: {len(bed_bath_elements)}")
                for elem in bed_bath_elements:
                    print(f"    Bed/Bath: {elem.strip()}")
                
                # Look for square footage
                sqft_elements = container.find_all(string=lambda text: text and any(word in text.lower() for word in ['sq', 'ft', 'ft²']))
                print(f"  Square footage elements: {len(sqft_elements)}")
                for elem in sqft_elements:
                    print(f"    SqFt: {elem.strip()}")
                
                # Show all text content for debugging
                all_text = container.get_text(separator=' | ', strip=True)
                print(f"  All text content: {all_text[:200]}...")
                
                # Show HTML structure
                print(f"  HTML structure:")
                for child in container.children:
                    if hasattr(child, 'name') and child.name:
                        print(f"    <{child.name} class='{' '.join(child.get('class', []))}'>")
        
        # NEW: Look for specific data patterns in the HTML
        print(f"\n=== LOOKING FOR SPECIFIC DATA PATTERNS ===")
        
        # Look for structured data (JSON-LD)
        script_tags = soup.find_all('script', type='application/ld+json')
        print(f"Found {len(script_tags)} JSON-LD script tags")
        
        for i, script in enumerate(script_tags[:3]):
            try:
                import json
                data = json.loads(script.string)
                print(f"\nScript {i+1} data:")
                if isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict) and item.get('@type') == 'SingleFamilyResidence':
                            print(f"  Type: {item.get('@type')}")
                            print(f"  Name: {item.get('name')}")
                            print(f"  Address: {item.get('address', {}).get('streetAddress')}")
                            print(f"  Price: {item.get('offers', {}).get('price')}")
                            print(f"  Bedrooms: {item.get('numberOfBedrooms')}")
                            print(f"  Bathrooms: {item.get('numberOfBathrooms')}")
                            print(f"  Square Feet: {item.get('floorSize', {}).get('value')}")
            except Exception as e:
                print(f"  Error parsing script {i+1}: {e}")
        
        # Look for specific class names that might contain data
        print(f"\n=== LOOKING FOR SPECIFIC CLASS NAMES ===")
        
        # Look for price-related classes
        price_classes = soup.find_all(class_=lambda x: x and any(word in x.lower() for word in ['price', 'cost', 'rent']))
        print(f"Elements with price-related classes: {len(price_classes)}")
        
        # Look for address-related classes
        address_classes = soup.find_all(class_=lambda x: x and any(word in x.lower() for word in ['address', 'location', 'street']))
        print(f"Elements with address-related classes: {len(address_classes)}")
        
        # Look for stats-related classes
        stats_classes = soup.find_all(class_=lambda x: x and any(word in x.lower() for word in ['stats', 'info', 'details']))
        print(f"Elements with stats-related classes: {len(stats_classes)}")
        
        # Show examples of these classes
        if price_classes:
            print(f"\nFirst few price-related elements:")
            for i, elem in enumerate(price_classes[:3]):
                print(f"  {i+1}. Class: {elem.get('class')} - Text: {elem.get_text(strip=True)[:100]}")
        
        if address_classes:
            print(f"\nFirst few address-related elements:")
            for i, elem in enumerate(address_classes[:3]):
                print(f"  {i+1}. Class: {elem.get('class')} - Text: {elem.get_text(strip=True)[:100]}")
        
        if stats_classes:
            print(f"\nFirst few stats-related elements:")
            for i, elem in enumerate(stats_classes[:3]):
                print(f"  {i+1}. Class: {elem.get('class')} - Text: {elem.get_text(strip=True)[:100]}")
        
    except Exception as e:
        print(f"Error: {e}")

def test_redfin_scraper():
    """Test the updated Redfin scraper"""
    print("\n" + "="*50)
    print("TESTING UPDATED REDFIN SCRAPER")
    print("="*50)
    
    try:
        from scrapers.redfin_scraper import RedfinScraper
        from models import UserPreferences
        
        # Create a test preferences object
        preferences = UserPreferences(
            price_min=None,
            price_max=None,
            bedrooms_min=2,
            bathrooms_min=1.5,
            max_rail_distance_miles=5.0,
            preferred_rail_lines=[],
            property_type='house',
            amenities=[],
            pet_friendly=None,
            furnished=None
        )
        
        # Create scraper instance
        scraper = RedfinScraper(headless=True)
        
        # Test scraping with limited results
        print("Testing Redfin scraper with max_results=5...")
        properties = scraper.scrape_listings(preferences, max_results=5)
        
        print(f"\nScraped {len(properties)} properties:")
        for i, prop in enumerate(properties):
            print(f"\nProperty {i+1}:")
            print(f"  Title: {prop.title}")
            print(f"  Address: {prop.address}")
            print(f"  Price: ${prop.price}")
            print(f"  Bedrooms: {prop.bedrooms}")
            print(f"  Bathrooms: {prop.bathrooms}")
            print(f"  Square Feet: {prop.square_feet}")
            print(f"  Source URL: {prop.source_url}")
        
    except Exception as e:
        print(f"Error testing Redfin scraper: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_redfin_structure()
    test_redfin_scraper()
