"""
Zillow scraper for Denver rental properties
"""

import re
import time
from typing import List, Optional
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from .base_scraper import BaseScraper
from models import RentalProperty, UserPreferences

class ZillowScraper(BaseScraper):
    """Scraper for Zillow Denver rental listings"""
    
    def __init__(self, headless: bool = True):
        super().__init__(headless)
        self.base_url = "https://www.zillow.com"
        self.search_url = "https://www.zillow.com/denver-co/houses-for-rent/"
    
    def scrape_listings(self, preferences: UserPreferences, max_results: int = 50) -> List[RentalProperty]:
        """Scrape rental listings from Zillow Denver based on user preferences"""
        properties = []
        
        try:
            # Build search URL with preferences
            search_url = self.search_url
            
            # Add filters to URL if possible
            if preferences.price_min or preferences.price_max:
                # Zillow doesn't support direct URL parameters for price, will filter after scraping
                pass
            
            print(f"Scraping Zillow: {search_url}")
            
            # Use Selenium for Zillow as it's heavily JavaScript-based
            if not self.driver:
                self.setup_driver()
            
            if not self.driver:
                print("Failed to setup driver for Zillow")
                return properties
            
            try:
                self.driver.get(search_url)
                time.sleep(5)  # Wait for page to load
                
                # Scroll down to load more results
                for i in range(3):
                    self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(2)
                
                content = self.driver.page_source
            except Exception as e:
                print(f"Selenium failed for Zillow: {e}")
                return properties
            
            if not content:
                print("Failed to get Zillow content")
                return properties
            
            soup = BeautifulSoup(content, 'html.parser')
            
            # Find property listings - Zillow uses different selectors
            listings = []
            
            # Try multiple selectors for Zillow
            listings = soup.find_all('article', class_='list-card')
            if not listings:
                listings = soup.find_all('div', class_='property-card-data')
            if not listings:
                listings = soup.find_all('div', class_='list-card-info')
            if not listings:
                listings = soup.find_all('div', {'data-testid': 'property-card'})
            
            if not listings:
                print("No property listings found on Zillow")
                return properties
            
            print(f"Found {len(listings)} potential listings on Zillow")
            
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
                            print(f"Processed Zillow listing {i+1}: {property_obj.title[:30]}...")
                except Exception as e:
                    print(f"Error processing Zillow listing {i}: {e}")
                    continue
            
            print(f"Scraped {len(properties)} properties from Zillow")
            
            # Filter properties based on preferences
            filtered_properties = self.filter_properties_by_preferences(properties, preferences)
            print(f"Filtered to {len(filtered_properties)} properties matching preferences")
            
        except Exception as e:
            print(f"Error scraping Zillow: {e}")
        
        return filtered_properties
    
    def _extract_listing_data(self, listing_element) -> Optional[dict]:
        """Extract data from a single listing element"""
        try:
            # Extract title and link
            title = "Denver Rental Property"
            listing_url = ""
            
            title_elem = listing_element.find('a', class_='property-card-link')
            if not title_elem:
                title_elem = listing_element.find('a', href=True)
            if not title_elem:
                title_elem = listing_element.find('h3')
            
            if title_elem:
                title = title_elem.get_text(strip=True) or "Denver Rental Property"
                href = title_elem.get('href', '')
                if href.startswith('/'):
                    listing_url = self.base_url + href
                else:
                    listing_url = href
            
            # Extract price
            price = None
            price_elem = listing_element.find('span', class_='property-price')
            if not price_elem:
                price_elem = listing_element.find('span', class_='price')
            if not price_elem:
                price_elem = listing_element.find('div', class_='price')
            if not price_elem:
                price_elem = listing_element.find('span', string=re.compile(r'\$'))
            
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                price = self._extract_price(price_text)
            
            # If still no price, search in all text content
            if not price:
                price_elements = listing_element.find_all(string=lambda text: text and '$' in text and re.search(r'\$[\d,]+', text))
                for price_elem in price_elements:
                    price = self._extract_price(price_elem)
                    if price:
                        break
            
            if not price:
                return None
            
            # Extract bedrooms and bathrooms
            bedrooms = None
            bathrooms = None
            
            # Look for housing info in the listing
            housing_elem = listing_element.find('ul', class_='property-info')
            if not housing_elem:
                housing_elem = listing_element.find('div', class_='property-info')
            if not housing_elem:
                housing_elem = listing_element.find('div', class_='list-card-details')
            
            if housing_elem:
                housing_text = housing_elem.get_text(strip=True)
                bedrooms = self._extract_bedrooms(housing_text)
                bathrooms = self._extract_bathrooms(housing_text)
            
            # Use defaults if not found
            if not bedrooms:
                bedrooms = 2
            if not bathrooms:
                bathrooms = 1.0
            
            # Extract square footage
            square_feet = None
            if housing_elem:
                square_feet = self._extract_square_feet(housing_elem.get_text(strip=True))
            
            # Extract address
            address = "Denver, CO"
            address_elem = listing_element.find('address', class_='list-card-addr')
            if not address_elem:
                address_elem = listing_element.find('div', class_='list-card-addr')
            if not address_elem:
                address_elem = listing_element.find('span', class_='list-card-addr')
            
            if address_elem:
                address_text = address_elem.get_text(strip=True)
                address = self._extract_address(address_text)
            
            # Extract title/description
            if title == "Denver Rental Property":
                title = f"{bedrooms}BR {bathrooms}BA House in {address}"
            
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
                'description': f'Rental property in {address}',
                'amenities': [],
                'source_website': 'Zillow',
                'source_url': listing_url,
                'listing_id': self._extract_listing_id(listing_url)
            }
            
        except Exception as e:
            print(f"Error extracting Zillow listing data: {e}")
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
            r'(\d+)\s*ft²',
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
            'park hill', 'washington park', 'capitol hill', 'cherry creek', 'highland',
            'baker', 'speer', 'cheesman park', 'city park', 'colfax', 'uptown'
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
        
        # Zillow URLs typically have a unique identifier
        match = re.search(r'/homedetails/([^/]+)', url)
        if match:
            return match.group(1)
        
        return None
