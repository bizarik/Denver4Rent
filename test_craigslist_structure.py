#!/usr/bin/env python3
"""
Test script to examine Craigslist HTML structure
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import requests
from fake_useragent import UserAgent
from bs4 import BeautifulSoup

def test_craigslist_structure():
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
        print(f"Status: {response.status_code}")
        print(f"Content length: {len(response.text)}")
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Look for different possible listing selectors
        print("\nLooking for listings...")
        
        # Try the current selector
        listings = soup.find_all('li', class_='cl-search-result')
        print(f"Found {len(listings)} listings with 'cl-search-result' class")
        
        # Try other possible selectors
        all_li = soup.find_all('li')
        print(f"Total <li> elements: {len(all_li)}")
        
        # Look for any elements that might contain listings
        search_results = soup.find_all(class_='search-result')
        print(f"Elements with 'search-result' class: {len(search_results)}")
        
        # Look for any elements with 'result' in class name
        result_elements = soup.find_all(class_=lambda x: x and 'result' in x)
        print(f"Elements with 'result' in class name: {len(result_elements)}")
        
        # Look for any elements with 'listing' in class name
        listing_elements = soup.find_all(class_=lambda x: x and 'listing' in x)
        print(f"Elements with 'listing' in class name: {len(listing_elements)}")
        
        # Look for any elements with 'cl-' prefix
        cl_elements = soup.find_all(class_=lambda x: x and x.startswith('cl-'))
        print(f"Elements with 'cl-' prefix: {len(cl_elements)}")
        
        # Show first few class names
        if cl_elements:
            print("\nFirst few 'cl-' class names:")
            for i, elem in enumerate(cl_elements[:10]):
                print(f"  {i+1}. {elem.get('class', [])}")
        
        # Look for any links that might be listings
        links = soup.find_all('a', href=True)
        listing_links = [link for link in links if '/apa/' in link.get('href', '')]
        print(f"\nLinks containing '/apa/': {len(listing_links)}")
        
        if listing_links:
            print("First few listing links:")
            for i, link in enumerate(listing_links[:5]):
                print(f"  {i+1}. {link.get('href')} - {link.get_text(strip=True)[:100]}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_craigslist_structure()
