"""
Main search engine for Denver4Rent app
Coordinates all scrapers and manages the search process
"""

import time
from typing import List, Dict, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd

from models import UserPreferences, RentalProperty, SearchResult
from utils import (
    sort_properties_by_score, filter_properties, 
    create_property_summary, format_price_range
)
from config import APP_SETTINGS, PROPERTY_WEBSITES, SCRAPER_CONFIG

# Import scrapers
from scrapers.craigslist_scraper import CraigslistScraper
from scrapers.zillow_scraper import ZillowScraper
from scrapers.redfin_scraper import RedfinScraper
from scrapers.mock_scraper import MockScraper  # Temporary for testing

class Denver4RentSearchEngine:
    """Main search engine for finding rental properties"""
    
    def __init__(self):
        # Initialize scrapers based on configuration
        self.scrapers = {}
        
        if SCRAPER_CONFIG['scraper_settings']['mock']['enabled']:
            self.scrapers['mock'] = MockScraper()
        
        if SCRAPER_CONFIG['scraper_settings']['craigslist']['enabled']:
            self.scrapers['craigslist'] = CraigslistScraper()
        
        if SCRAPER_CONFIG['scraper_settings']['zillow']['enabled']:
            self.scrapers['zillow'] = ZillowScraper()
        
        if SCRAPER_CONFIG['scraper_settings']['redfin']['enabled']:
            self.scrapers['redfin'] = RedfinScraper()
        
        self.search_history = []
        print(f"Initialized {len(self.scrapers)} scrapers: {list(self.scrapers.keys())}")
    
    def search_properties(self, preferences: UserPreferences, max_results: int = None) -> SearchResult:
        """
        Search for rental properties based on user preferences
        
        Args:
            preferences: User preferences for the search
            max_results: Maximum number of results to return
            
        Returns:
            SearchResult object with properties and metadata
        """
        if max_results is None:
            max_results = APP_SETTINGS['max_total_results']
        
        start_time = time.time()
        print(f"Starting property search with preferences: {preferences}")
        
        # Collect properties from all sources
        all_properties = []
        sources_searched = []
        
        # Use ThreadPoolExecutor for parallel scraping
        with ThreadPoolExecutor(max_workers=len(self.scrapers)) as executor:
            future_to_scraper = {}
            
            for name, scraper in self.scrapers.items():
                future = executor.submit(
                    self._scrape_source, 
                    scraper, 
                    preferences, 
                    APP_SETTINGS['max_results_per_site']
                )
                future_to_scraper[future] = name
            
            # Collect results as they complete
            for future in as_completed(future_to_scraper):
                scraper_name = future_to_scraper[future]
                try:
                    properties = future.result()
                    if properties:
                        all_properties.extend(properties)
                        sources_searched.append(scraper_name)
                        print(f"Completed {scraper_name}: {len(properties)} properties")
                except Exception as e:
                    print(f"Error with {scraper_name} scraper: {e}")
        
        # Filter properties based on preferences
        filtered_properties = filter_properties(all_properties, preferences)
        print(f"Filtered to {len(filtered_properties)} properties")
        
        # Calculate match scores and sort
        scored_properties = sort_properties_by_score(filtered_properties, preferences)
        
        # Limit results
        final_properties = scored_properties[:max_results]
        
        # Calculate search duration
        search_duration = time.time() - start_time
        
        # Create search result
        search_result = SearchResult(
            properties=final_properties,
            total_found=len(final_properties),
            search_duration=search_duration,
            sources_searched=sources_searched,
            filters_applied={
                'price_range': format_price_range(preferences.price_min, preferences.price_max),
                'bedrooms_min': preferences.bedrooms_min,
                'bathrooms_min': preferences.bathrooms_min,
                'max_rail_distance': f"{preferences.max_rail_distance_miles} miles",
                'property_type': preferences.property_type
            }
        )
        
        # Store in search history
        self.search_history.append(search_result)
        
        print(f"Search completed in {search_duration:.2f} seconds")
        print(f"Found {len(final_properties)} properties from {len(sources_searched)} sources")
        
        return search_result
    
    def _scrape_source(self, scraper, preferences: UserPreferences, max_results: int) -> List[RentalProperty]:
        """Scrape a single source with error handling"""
        try:
            with scraper:
                properties = scraper.scrape_listings(max_results)
                
                # Filter properties that don't meet basic criteria
                valid_properties = []
                for prop in properties:
                    if self._is_valid_property(prop, preferences):
                        valid_properties.append(prop)
                
                return valid_properties
                
        except Exception as e:
            print(f"Error scraping with {scraper.__class__.__name__}: {e}")
            return []
    
    def _is_valid_property(self, property: RentalProperty, preferences: UserPreferences) -> bool:
        """Check if a property meets basic validity criteria"""
        # Must have required fields
        if not all([property.title, property.address, property.price, 
                   property.bedrooms, property.bathrooms]):
            return False
        
        # Must be in Denver metro area
        if not self._is_in_denver_metro(property):
            return False
        
        # Must be the right property type
        if preferences.property_type and property.property_type != preferences.property_type:
            return False
        
        return True
    
    def _is_in_denver_metro(self, property: RentalProperty) -> bool:
        """Check if property is in Denver metro area"""
        # Check city name
        denver_cities = [
            'denver', 'aurora', 'lakewood', 'westminster', 'arvada', 
            'englewood', 'littleton', 'broomfield', 'golden', 'wheat ridge'
        ]
        
        if property.city.lower() in denver_cities:
            return True
        
        # Check coordinates if available
        if property.latitude and property.longitude:
            # Basic bounds check for Denver metro
            if (39.5 <= property.latitude <= 40.0 and 
                -105.5 <= property.longitude <= -104.5):
                return True
        
        return False
    
    def get_search_summary(self, search_result: SearchResult) -> Dict[str, Any]:
        """Get a summary of search results for display"""
        if not search_result.properties:
            return {
                'total_properties': 0,
                'message': 'No properties found matching your criteria'
            }
        
        properties = search_result.properties
        
        # Price statistics
        prices = [p.price for p in properties if p.price]
        price_stats = {
            'min': min(prices) if prices else 0,
            'max': max(prices) if prices else 0,
            'avg': sum(prices) / len(prices) if prices else 0
        }
        
        # Bedroom statistics
        bedrooms = [p.bedrooms for p in properties if p.bedrooms]
        bedroom_stats = {
            'min': min(bedrooms) if bedrooms else 0,
            'max': max(bedrooms) if bedrooms else 0,
            'avg': sum(bedrooms) / len(bedrooms) if bedrooms else 0
        }
        
        # Rail proximity statistics
        rail_distances = [p.distance_to_rail_miles for p in properties if p.distance_to_rail_miles]
        rail_stats = {
            'min': min(rail_distances) if rail_distances else 0,
            'max': max(rail_distances) if rail_distances else 0,
            'avg': sum(rail_distances) / len(rail_distances) if rail_distances else 0,
            'near_rail': len([p for p in properties if p.distance_to_rail_miles and p.distance_to_rail_miles <= 1.0])
        }
        
        # Top properties by score
        top_properties = properties[:5]
        top_summaries = [create_property_summary(p) for p in top_properties]
        
        return {
            'total_properties': len(properties),
            'search_duration': f"{search_result.search_duration:.2f} seconds",
            'sources_searched': search_result.sources_searched,
            'price_statistics': price_stats,
            'bedroom_statistics': bedroom_stats,
            'rail_proximity_statistics': rail_stats,
            'top_properties': top_summaries,
            'filters_applied': search_result.filters_applied
        }
    
    def export_results(self, search_result: SearchResult, format: str = 'csv') -> str:
        """Export search results to various formats"""
        if not search_result.properties:
            return "No results to export"
        
        if format.lower() == 'csv':
            return self._export_to_csv(search_result.properties)
        elif format.lower() == 'json':
            return self._export_to_json(search_result.properties)
        else:
            return f"Unsupported format: {format}"
    
    def _export_to_csv(self, properties: List[RentalProperty]) -> str:
        """Export properties to CSV format"""
        try:
            # Convert to DataFrame
            data = []
            for prop in properties:
                data.append({
                    'Title': prop.title,
                    'Address': f"{prop.address}, {prop.city}, {prop.state} {prop.zip_code}",
                    'Price': prop.price,
                    'Bedrooms': prop.bedrooms,
                    'Bathrooms': prop.bathrooms,
                    'Square Feet': prop.square_feet,
                    'Nearest Rail Station': prop.nearest_rail_station,
                    'Rail Line': prop.nearest_rail_line,
                    'Distance to Rail (miles)': prop.distance_to_rail_miles,
                    'Match Score': f"{prop.match_score:.1%}",
                    'Source': prop.source_website,
                    'URL': prop.source_url
                })
            
            df = pd.DataFrame(data)
            filename = f"denver_rentals_{int(time.time())}.csv"
            df.to_csv(filename, index=False)
            return f"Results exported to {filename}"
            
        except Exception as e:
            return f"Error exporting to CSV: {e}"
    
    def _export_to_json(self, properties: List[RentalProperty]) -> str:
        """Export properties to JSON format"""
        try:
            import json
            
            data = [prop.to_dict() for prop in properties]
            filename = f"denver_rentals_{int(time.time())}.json"
            
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            
            return f"Results exported to {filename}"
            
        except Exception as e:
            return f"Error exporting to JSON: {e}"
    
    def get_search_history(self) -> List[SearchResult]:
        """Get search history"""
        return self.search_history
    
    def clear_search_history(self):
        """Clear search history"""
        self.search_history.clear()
