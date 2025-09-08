#!/usr/bin/env python3
"""
Test script to examine detailed Craigslist listing structure
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import requests
from fake_useragent import UserAgent
from bs4 import BeautifulSoup

def test_craigslist_detail():
    ua = UserAgent()
    headers = {
        'User-Agent': ua.random,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
    
    url = "https://denver.craigslist.org/search/apa?housing_type=6&availabilityMode=0&sale_date=all+dates&min_price=1000&max_price=3000&bedrooms=2"
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find the first listing
        listings = soup.find_all('li', class_='cl-static-search-result')
        if not listings:
            print("No listings found!")
            return
        
        first_listing = listings[0]
        print("First listing HTML structure:")
        print("=" * 50)
        print(first_listing.prettify())
        print("=" * 50)
        
        # Try to find elements with different selectors
        print("\nTrying different selectors:")
        
        # Title
        title_elem = first_listing.find('a', class_='cl-app-title')
        if title_elem:
            print(f"✓ Found title with 'cl-app-title': {title_elem.get_text(strip=True)}")
        else:
            print("✗ No 'cl-app-title' found")
            # Try to find any link
            any_link = first_listing.find('a')
            if any_link:
                print(f"  But found link: {any_link.get_text(strip=True)}")
                print(f"  Link classes: {any_link.get('class', [])}")
        
        # Price
        price_elem = first_listing.find('span', class_='price')
        if price_elem:
            print(f"✓ Found price with 'price': {price_elem.get_text(strip=True)}")
        else:
            print("✗ No 'price' found")
            # Try to find any span
            spans = first_listing.find_all('span')
            print(f"  Found {len(spans)} spans:")
            for i, span in enumerate(spans[:5]):
                print(f"    {i+1}. {span.get('class', [])} - {span.get_text(strip=True)[:50]}")
        
        # Meta/address
        meta_elem = first_listing.find('div', class_='meta')
        if meta_elem:
            print(f"✓ Found meta with 'meta': {meta_elem.get_text(strip=True)}")
        else:
            print("✗ No 'meta' found")
            # Try to find any div
            divs = first_listing.find_all('div')
            print(f"  Found {len(divs)} divs:")
            for i, div in enumerate(divs[:5]):
                print(f"    {i+1}. {div.get('class', [])} - {div.get_text(strip=True)[:50]}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_craigslist_detail()
