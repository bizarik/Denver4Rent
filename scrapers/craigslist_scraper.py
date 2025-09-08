"""
Craigslist scraper for Denver rental properties
"""

import re
import time
from typing import List, Optional
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from .base_scraper import BaseScraper
from models import RentalProperty
from models import UserPreferences

class CraigslistScraper(BaseScraper):
    """Scraper for Craigslist Denver rental listings"""
    
    def __init__(self, headless: bool = True):
        super().__init__(headless)
        self.base_url = "https://denver.craigslist.org"
        self.search_url = "https://denver.craigslist.org/search/apa"
    
    def scrape_listings(self, preferences: UserPreferences, max_results: int = 50) -> List[RentalProperty]:
        """Scrape rental listings from Craigslist Denver based on user preferences"""
        properties = []
        
        try:
            # Build search URL with preferences
            search_params = {
                'housing_type': '6',  # 6 = house
                'availabilityMode': '0',
                'sale_date': 'all+dates'
            }
            
            # Add price filters if specified
            if preferences.price_min:
                search_params['min_price'] = str(int(preferences.price_min))
            if preferences.price_max:
                search_params['max_price'] = str(int(preferences.price_max))
            
            # Add bedroom filter if specified
            if preferences.bedrooms_min:
                search_params['bedrooms'] = str(preferences.bedrooms_min)
            
            search_url = f"{self.search_url}?{'&'.join([f'{k}={v}' for k, v in search_params.items()])}"
            
            print(f"Scraping Craigslist: {search_url}")
            
            # Use Selenium for better JavaScript handling
            if not self.driver:
                self.setup_driver()
            
            if not self.driver:
                print("Failed to setup driver, falling back to requests")
                content = self.get_page_content(search_url)
            else:
                try:
                    self.driver.get(search_url)
                    time.sleep(3)  # Wait for page to load
                    content = self.driver.page_source
                except Exception as e:
                    print(f"Selenium failed: {e}, falling back to requests")
                    content = self.get_page_content(search_url)
            
            if not content:
                print("Failed to get Craigslist content")
                return properties
            
            soup = BeautifulSoup(content, 'html.parser')
            
            # Find property listings - try multiple selectors
            listings = []
            
            # Try modern Craigslist selectors
            listings = soup.find_all('li', class_='cl-static-search-result')
            if not listings:
                listings = soup.find_all('div', class_='cl-app')
            if not listings:
                listings = soup.find_all('div', class_='result-row')
            if not listings:
                listings = soup.find_all('div', class_='search-result')
            
            print(f"Found {len(listings)} potential listings")
            
            for i, listing in enumerate(listings[:max_results]):
                try:
                    # Add delay between processing listings
                    if i > 0:
                        time.sleep(0.5)
                    
                    property_data = self._extract_listing_data(listing)
                    if property_data:
                        property_obj = self.process_property_data(property_data)
                        if property_obj:
                            properties.append(property_obj)
                            print(f"Processed listing {i+1}: {property_obj.title[:30]}...")
                except Exception as e:
                    print(f"Error processing Craigslist listing {i}: {e}")
                    continue
            
            print(f"Scraped {len(properties)} properties from Craigslist")
            
            # Filter properties based on preferences
            filtered_properties = self.filter_properties_by_preferences(properties, preferences)
            print(f"Filtered to {len(filtered_properties)} properties matching preferences")
            
        except Exception as e:
            print(f"Error scraping Craigslist: {e}")
        
        return filtered_properties
    
    def _extract_listing_data(self, listing_element) -> Optional[dict]:
        """Extract data from a single listing element"""
        try:
            # Extract title and link
            title = "Denver Rental Property"
            listing_url = ""
            
            # Try multiple selectors for title
            title_elem = listing_element.find('div', class_='title')
            if not title_elem:
                title_elem = listing_element.find('a', class_='result-title')
            if not title_elem:
                title_elem = listing_element.find('h3')
            if not title_elem:
                title_elem = listing_element.find('a', href=True)
            
            if title_elem:
                title = title_elem.get_text(strip=True) or "Denver Rental Property"
                # Get the link from the parent <a> tag or the element itself
                if title_elem.name == 'a':
                    listing_url = title_elem.get('href', '')
                else:
                    link_elem = listing_element.find('a', href=True)
                    if link_elem:
                        listing_url = link_elem.get('href', '')
                
                # Make URL absolute if it's relative
                if listing_url.startswith('/'):
                    listing_url = self.base_url + listing_url
            
            # Extract price
            price = None
            price_elem = listing_element.find('div', class_='price')
            if not price_elem:
                price_elem = listing_element.find('span', class_='result-price')
            if not price_elem:
                price_elem = listing_element.find('span', string=re.compile(r'\$'))
            
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                price = self._extract_price(price_text)
            
            if not price:
                return None
            
            # Extract bedrooms and bathrooms
            bedrooms = None
            bathrooms = None
            
            # Look for housing info in title or description
            housing_info = title.lower()
            bedrooms = self._extract_bedrooms(housing_info)
            bathrooms = self._extract_bathrooms(housing_info)
            
            # If not found in title, try to get from listing page
            if not bedrooms or not bathrooms:
                listing_data = self._get_listing_details(listing_url)
                if listing_data:
                    if not bedrooms:
                        bedrooms = listing_data.get('bedrooms')
                    if not bathrooms:
                        bathrooms = listing_data.get('bathrooms')
            
            # Use defaults if still not found
            if not bedrooms:
                bedrooms = 2  # Default
            if not bathrooms:
                bathrooms = 1.0  # Default
            
            # Extract address
            address_elem = listing_element.find('div', class_='location')
            if not address_elem:
                address_elem = listing_element.find('span', class_='result-hood')
            if not address_elem:
                address_elem = listing_element.find('div', class_='meta')
            
            address = "Denver, CO"  # Default
            if address_elem:
                address_text = address_elem.get_text(strip=True)
                address = self._extract_address(address_text)
            
            # Extract square footage if available
            square_feet = None
            # Look for square footage in the title or details
            details_elem = listing_element.find('div', class_='details')
            if details_elem:
                details_text = details_elem.get_text(strip=True)
                square_feet = self._extract_square_feet(details_text)
            
            return {
                'title': title,
                'address': address,
                'city': 'Denver',
                'state': 'CO',
                'zip_code': '',
                'price': price,
                'bedrooms': bedrooms,
                'bathrooms': bathrooms,
                'square_feet': square_feet,
                'property_type': 'house',
                'description': '',
                'amenities': [],
                'source_website': 'Craigslist',
                'source_url': listing_url,
                'listing_id': self._extract_listing_id(listing_url)
            }
            
        except Exception as e:
            print(f"Error extracting listing data: {e}")
            return None
    
    def _get_listing_details(self, listing_url: str) -> Optional[dict]:
        """Get detailed information from individual listing page"""
        try:
            content = self.get_page_content(listing_url)
            if not content:
                return None
            
            soup = BeautifulSoup(content, 'html.parser')
            
            details = {}
            
            # Look for housing info in the page
            housing_elem = soup.find('span', class_='housing')
            if housing_elem:
                housing_text = housing_elem.get_text(strip=True)
                details['bedrooms'] = self._extract_bedrooms(housing_text)
                details['bathrooms'] = self._extract_bathrooms(housing_text)
                details['square_feet'] = self._extract_square_feet(housing_text)
            
            # Look for description
            desc_elem = soup.find('section', id='postingbody')
            if desc_elem:
                details['description'] = desc_elem.get_text(strip=True)
            
            return details
            
        except Exception as e:
            print(f"Error getting listing details: {e}")
            return None
    
    def _extract_price(self, price_text: str) -> Optional[float]:
        """Extract price from text"""
        if not price_text:
            return None
        
        # Remove '$' and any non-numeric characters
        price_match = re.search(r'[\$]?([0-9,]+)', price_text)
        if price_match:
            try:
                return float(price_match.group(1).replace(',', ''))
            except ValueError:
                pass
        
        return None
    
    def _extract_bedrooms(self, text: str) -> Optional[int]:
        """Extract number of bedrooms from text"""
        if not text:
            return None
        
        # Common patterns
        patterns = [
            r'(\d+)\s*br',      # 2 br
            r'(\d+)\s*bed',     # 2 bed
            r'(\d+)\s*bedroom', # 2 bedroom
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                try:
                    return int(match.group(1))
                except ValueError:
                    continue
        
        return None
    
    def _extract_bathrooms(self, text: str) -> Optional[float]:
        """Extract number of bathrooms from text"""
        if not text:
            return None
        
        # Common patterns
        patterns = [
            r'(\d+(?:\.\d+)?)\s*ba',      # 2.5 ba
            r'(\d+(?:\.\d+)?)\s*bath',    # 2.5 bath
            r'(\d+(?:\.\d+)?)\s*bathroom', # 2.5 bathroom
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                try:
                    return float(match.group(1))
                except ValueError:
                    continue
        
        return None
    
    def _extract_square_feet(self, text: str) -> Optional[int]:
        """Extract square footage from text"""
        if not text:
            return None
        
        # Look for patterns like "1000ft2", "1000 sqft", etc.
        patterns = [
            r'(\d+)\s*ft2',
            r'(\d+)\s*sq\s*ft',
            r'(\d+)\s*sqft',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                try:
                    return int(match.group(1))
                except ValueError:
                    continue
        
        return None
    
    def _extract_address(self, text: str) -> str:
        """Extract address from text"""
        if not text:
            return "Denver, CO"
        
        # Try to extract neighborhood or area
        denver_areas = [
            'capitol hill', 'cherry creek', 'highland', 'lodo', 'rino', 'five points',
            'park hill', 'washington park', 'capitol hill', 'cherry creek', 'highland'
        ]
        
        text_lower = text.lower()
        for area in denver_areas:
            if area in text_lower:
                return f"{area.title()}, Denver, CO"
        
        return "Denver, CO"
    
    def _extract_listing_id(self, url: str) -> Optional[str]:
        """Extract listing ID from URL"""
        if not url:
            return None
        
        # Craigslist URLs typically end with .html
        match = re.search(r'/([^/]+)\.html$', url)
        if match:
            return match.group(1)
        
        return None
