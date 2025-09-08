"""
Base scraper class for property websites
"""

import time
import random
from abc import ABC, abstractmethod
from typing import List, Optional
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent
from models import RentalProperty, UserPreferences
from utils import (
    geocode_address, extract_price_from_text, 
    extract_bedrooms_from_text, extract_bathrooms_from_text,
    find_nearest_rail_station
)
import uuid

class BaseScraper(ABC):
    """Base class for all property scrapers"""
    
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.driver = None
        self.session = requests.Session()
        self.ua = UserAgent()
        self.setup_session()
    
    def setup_session(self):
        """Setup requests session with headers"""
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def setup_driver(self):
        """Setup Selenium WebDriver"""
        if self.driver:
            return
        
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument('--headless')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument(f'--user-agent={self.ua.random}')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        try:
            # Try to use system Chrome first
            try:
                self.driver = webdriver.Chrome(options=chrome_options)
            except:
                # Fallback to ChromeDriverManager
                driver_path = ChromeDriverManager().install()
                service = webdriver.chrome.service.Service(driver_path)
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
                
            # Hide automation indicators
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
        except Exception as e:
            print(f"Failed to setup Chrome driver: {e}")
            # Fallback to requests-only mode
            self.driver = None
    
    def cleanup(self):
        """Clean up resources"""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def random_delay(self, min_seconds: float = 1.0, max_seconds: float = 3.0):
        """Random delay to avoid being blocked"""
        time.sleep(random.uniform(min_seconds, max_seconds))
    
    def get_page_with_selenium(self, url: str) -> Optional[str]:
        """Get page content using Selenium"""
        try:
            if not self.driver:
                self.setup_driver()
            
            if not self.driver:
                return None
            
            self.driver.get(url)
            self.random_delay(2, 4)  # Longer delay for Selenium
            
            # Wait for page to load
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
            except:
                pass  # Continue even if timeout
            
            return self.driver.page_source
            
        except Exception as e:
            print(f"Selenium error: {e}")
            return None
    
    def get_page_with_requests(self, url: str) -> Optional[str]:
        """Get page content using requests"""
        try:
            # Add random delay to avoid being blocked
            self.random_delay(1, 3)
            
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            return response.text
            
        except Exception as e:
            print(f"Requests error: {e}")
            return None
    
    def get_page_content(self, url: str) -> Optional[str]:
        """Get page content, trying Selenium first, then requests"""
        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                # Try Selenium first if available
                if self.driver:
                    content = self.get_page_with_selenium(url)
                    if content:
                        return content
                
                # Fallback to requests
                content = self.get_page_with_requests(url)
                if content:
                        return content
                
                # If both failed, wait and retry
                if attempt < max_retries - 1:
                    print(f"Attempt {attempt + 1} failed, retrying in 5 seconds...")
                    time.sleep(5)
                    
            except Exception as e:
                print(f"Attempt {attempt + 1} failed with error: {e}")
                if attempt < max_retries - 1:
                    time.sleep(5)
        
        print(f"Failed to get content from {url} after {max_retries} attempts")
        return None
    
    @abstractmethod
    def scrape_listings(self, preferences: UserPreferences, max_results: int = 50) -> List[RentalProperty]:
        """Scrape rental listings based on user preferences"""
        pass
    
    def filter_properties_by_preferences(self, properties: List[RentalProperty], preferences: UserPreferences) -> List[RentalProperty]:
        """Filter properties based on user preferences"""
        filtered = []
        
        for prop in properties:
            if self._meets_preferences(prop, preferences):
                filtered.append(prop)
        
        return filtered
    
    def _meets_preferences(self, property: RentalProperty, preferences: UserPreferences) -> bool:
        """Check if a property meets user preferences"""
        # Price range check
        if preferences.price_min and property.price < preferences.price_min:
            return False
        if preferences.price_max and property.price > preferences.price_max:
            return False
        
        # Bedrooms check
        if preferences.bedrooms_min and property.bedrooms < preferences.bedrooms_min:
            return False
        
        # Bathrooms check
        if preferences.bathrooms_min and property.bathrooms < preferences.bathrooms_min:
            return False
        
        # Property type check
        if preferences.property_type and property.property_type != preferences.property_type:
            return False
        
        # Pet friendly check
        if preferences.pet_friendly is not None and property.pet_friendly != preferences.pet_friendly:
            return False
        
        # Furnished check
        if preferences.furnished is not None and property.furnished != preferences.furnished:
            return False
        
        return True
    
    def process_property_data(self, raw_data: dict) -> Optional[RentalProperty]:
        """Process raw property data into RentalProperty object"""
        try:
            # Extract basic information
            title = raw_data.get('title', '')
            address = raw_data.get('address', '')
            city = raw_data.get('city', 'Denver')
            state = raw_data.get('state', 'CO')
            zip_code = raw_data.get('zip_code', '')
            price = raw_data.get('price', 0)
            bedrooms = raw_data.get('bedrooms', 0)
            bathrooms = raw_data.get('bathrooms', 0)
            square_feet = raw_data.get('square_feet')
            property_type = raw_data.get('property_type', 'house')
            description = raw_data.get('description', '')
            amenities = raw_data.get('amenities', [])
            pet_friendly = raw_data.get('pet_friendly')
            furnished = raw_data.get('furnished')
            source_website = raw_data.get('source_website', '')
            source_url = raw_data.get('source_url', '')
            listing_id = raw_data.get('listing_id')
            
            # Create property object
            property_obj = RentalProperty(
                id=listing_id or str(uuid.uuid4()),
                title=title,
                address=address,
                city=city,
                state=state,
                zip_code=zip_code,
                price=price,
                bedrooms=bedrooms,
                bathrooms=bathrooms,
                square_feet=square_feet,
                property_type=property_type,
                description=description,
                amenities=amenities,
                pet_friendly=pet_friendly,
                furnished=furnished,
                source_website=source_website,
                source_url=source_url,
                listing_id=listing_id
            )
            
            # Try to geocode the address
            if address and city and state:
                try:
                    lat, lng = geocode_address(f"{address}, {city}, {state}")
                    if lat and lng:
                        property_obj.latitude = lat
                        property_obj.longitude = lng
                        
                        # Find nearest rail station
                        station_info = find_nearest_rail_station(lat, lng)
                        if station_info and station_info[0]:  # Check if station name exists
                            property_obj.nearest_rail_station = station_info[0]
                            property_obj.nearest_rail_line = station_info[1]
                            property_obj.distance_to_rail_miles = station_info[2]
                except Exception as e:
                    print(f"Geocoding error for {address}: {e}")
            
            return property_obj
            
        except Exception as e:
            print(f"Error processing property data: {e}")
            return None
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.cleanup()
