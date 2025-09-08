#!/usr/bin/env python3
"""
Test script to check HTML content from websites
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import requests
from fake_useragent import UserAgent

def test_websites():
    ua = UserAgent()
    headers = {
        'User-Agent': ua.random,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
    
    # Test Craigslist
    print("Testing Craigslist...")
    try:
        url = "https://denver.craigslist.org/search/apa?housing_type=6&availabilityMode=0&sale_date=all+dates&min_price=1000&max_price=3000&bedrooms=2"
        response = requests.get(url, headers=headers, timeout=30)
        print(f"Status: {response.status_code}")
        print(f"Content length: {len(response.text)}")
        print(f"First 500 chars: {response.text[:500]}")
        print()
    except Exception as e:
        print(f"Error: {e}")
        print()
    
    # Test Zillow
    print("Testing Zillow...")
    try:
        url = "https://www.zillow.com/denver-co/houses-for-rent/"
        response = requests.get(url, headers=headers, timeout=30)
        print(f"Status: {response.status_code}")
        print(f"Content length: {len(response.text)}")
        print(f"First 500 chars: {response.text[:500]}")
        print()
    except Exception as e:
        print(f"Error: {e}")
        print()
    
    # Test Redfin
    print("Testing Redfin...")
    try:
        url = "https://www.redfin.com/city/5155/CO/Denver/rentals/filter/property-type=house"
        response = requests.get(url, headers=headers, timeout=30)
        print(f"Status: {response.status_code}")
        print(f"Content length: {len(response.text)}")
        print(f"First 500 chars: {response.text[:500]}")
        print()
    except Exception as e:
        print(f"Error: {e}")
        print()

if __name__ == "__main__":
    test_websites()
