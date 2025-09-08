"""
Mock scraper for testing purposes
Returns sample rental properties
"""

from typing import List
from .base_scraper import BaseScraper
from models import RentalProperty, UserPreferences

class MockScraper(BaseScraper):
    """Mock scraper that returns sample data for testing"""
    
    def __init__(self, headless: bool = True):
        super().__init__(headless)
        self.source_name = "Mock Data"
    
    def scrape_listings(self, preferences: UserPreferences, max_results: int = 50) -> List[RentalProperty]:
        """Return mock rental listings for testing"""
        print(f"Mock scraper: Generating {max_results} sample properties")
        
        # Create sample properties
        sample_properties = [
            {
                'title': 'Beautiful 3BR House in Capitol Hill',
                'address': '1234 E 17th Ave',
                'city': 'Denver',
                'state': 'CO',
                'zip_code': '80218',
                'price': 2500.0,
                'bedrooms': 3,
                'bathrooms': 2.0,
                'square_feet': 1800,
                'property_type': 'house',
                'description': 'Charming house in the heart of Capitol Hill with great amenities',
                'amenities': ['Hardwood floors', 'Updated kitchen', 'Backyard', 'Garage'],
                'pet_friendly': True,
                'furnished': False,
                'source_website': self.source_name,
                'source_url': 'https://example.com/1234',
                'listing_id': 'mock_001'
            },
            {
                'title': 'Modern 2BR Duplex Near Light Rail',
                'address': '5678 S Broadway',
                'city': 'Denver',
                'state': 'CO',
                'zip_code': '80209',
                'price': 2200.0,
                'bedrooms': 2,
                'bathrooms': 1.5,
                'square_feet': 1400,
                'property_type': 'duplex',
                'description': 'Modern duplex with easy access to light rail and shopping',
                'amenities': ['In-unit laundry', 'Dishwasher', 'Balcony', 'Parking'],
                'pet_friendly': False,
                'furnished': False,
                'source_website': self.source_name,
                'source_url': 'https://example.com/5678',
                'listing_id': 'mock_002'
            },
            {
                'title': 'Spacious 4BR Family Home in Cherry Creek',
                'address': '9012 E 1st Ave',
                'city': 'Denver',
                'state': 'CO',
                'zip_code': '80206',
                'price': 3800.0,
                'bedrooms': 4,
                'bathrooms': 3.0,
                'square_feet': 2400,
                'property_type': 'house',
                'description': 'Large family home in prestigious Cherry Creek neighborhood',
                'amenities': ['Gourmet kitchen', 'Master suite', 'Finished basement', 'Large yard'],
                'pet_friendly': True,
                'furnished': False,
                'source_website': self.source_name,
                'source_url': 'https://example.com/9012',
                'listing_id': 'mock_003'
            },
            {
                'title': 'Cozy 1BR House in Highlands',
                'address': '3456 W 32nd Ave',
                'city': 'Denver',
                'state': 'CO',
                'zip_code': '80211',
                'price': 1800.0,
                'bedrooms': 1,
                'bathrooms': 1.0,
                'square_feet': 900,
                'property_type': 'house',
                'description': 'Perfect starter home in trendy Highlands neighborhood',
                'amenities': ['Updated bathroom', 'Kitchen island', 'Front porch', 'Street parking'],
                'pet_friendly': True,
                'furnished': False,
                'source_website': self.source_name,
                'source_url': 'https://example.com/3456',
                'listing_id': 'mock_004'
            },
            {
                'title': 'Luxury 5BR Estate in Washington Park',
                'address': '7890 S Downing St',
                'city': 'Denver',
                'state': 'CO',
                'zip_code': '80210',
                'price': 5500.0,
                'bedrooms': 5,
                'bathrooms': 4.5,
                'square_feet': 3200,
                'property_type': 'house',
                'description': 'Luxury estate with stunning views and premium finishes',
                'amenities': ['Chef\'s kitchen', 'Wine cellar', 'Home theater', 'Pool'],
                'pet_friendly': True,
                'furnished': False,
                'source_website': self.source_name,
                'source_url': 'https://example.com/7890',
                'listing_id': 'mock_005'
            }
        ]
        
        # Convert to RentalProperty objects
        properties = []
        for i, data in enumerate(sample_properties[:max_results]):
            try:
                property_obj = self.process_property_data(data)
                if property_obj:
                    properties.append(property_obj)
            except Exception as e:
                print(f"Error processing mock property {i}: {e}")
                continue
        
        print(f"Mock scraper: Generated {len(properties)} properties")
        
        # Filter properties based on preferences
        filtered_properties = self.filter_properties_by_preferences(properties, preferences)
        print(f"Mock scraper: Filtered to {len(filtered_properties)} properties matching preferences")
        
        return filtered_properties
