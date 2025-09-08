"""
Utility functions for Denver4Rent app
"""

import math
import re
from typing import List, Tuple, Optional, Dict, Any
from geopy.distance import geodesic
from geopy.geocoders import Nominatim
import pandas as pd
from models import RentalProperty, RailStation, UserPreferences
from config import RTD_RAIL_LINES, APP_SETTINGS

def calculate_distance_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points in miles"""
    try:
        return geodesic((lat1, lon1), (lat2, lon2)).miles
    except Exception:
        return float('inf')

def find_nearest_rail_station(property_lat: float, property_lon: float) -> Tuple[str, str, float]:
    """
    Find the nearest RTD rail station to a property
    
    Returns:
        Tuple of (station_name, rail_line, distance_miles)
    """
    if not property_lat or not property_lon:
        return None, None, float('inf')
    
    min_distance = float('inf')
    nearest_station = None
    nearest_line = None
    
    for line_code, line_data in RTD_RAIL_LINES.items():
        for station in line_data['stations']:
            distance = calculate_distance_miles(
                property_lat, property_lon,
                station['lat'], station['lng']
            )
            if distance < min_distance:
                min_distance = distance
                nearest_station = station['name']
                nearest_line = line_code
    
    return nearest_station, nearest_line, min_distance

def geocode_address(address: str, city: str = "Denver", state: str = "CO") -> Tuple[Optional[float], Optional[float]]:
    """Geocode an address to get latitude and longitude"""
    try:
        geolocator = Nominatim(user_agent="denver4rent")
        full_address = f"{address}, {city}, {state}"
        location = geolocator.geocode(full_address)
        
        if location:
            return location.latitude, location.longitude
        return None, None
    except Exception as e:
        print(f"Geocoding error for {address}: {e}")
        return None, None

def extract_price_from_text(text: str) -> Optional[float]:
    """Extract price from text (e.g., '$1,500/month' -> 1500.0)"""
    if not text:
        return None
    
    # Remove common text and extract numbers
    text = text.lower().replace('month', '').replace('mo', '').replace('per month', '')
    
    # Find price patterns
    price_patterns = [
        r'\$([0-9,]+)',  # $1,500
        r'([0-9,]+)\s*per\s*month',  # 1500 per month
        r'([0-9,]+)\s*monthly',  # 1500 monthly
    ]
    
    for pattern in price_patterns:
        match = re.search(pattern, text)
        if match:
            try:
                price_str = match.group(1).replace(',', '')
                return float(price_str)
            except ValueError:
                continue
    
    return None

def extract_bedrooms_from_text(text: str) -> Optional[int]:
    """Extract number of bedrooms from text"""
    if not text:
        return None
    
    # Common patterns
    patterns = [
        r'(\d+)\s*bed',  # 2 bed
        r'(\d+)\s*br',   # 2 br
        r'(\d+)\s*bedroom',  # 2 bedroom
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            try:
                return int(match.group(1))
            except ValueError:
                continue
    
    return None

def extract_bathrooms_from_text(text: str) -> Optional[float]:
    """Extract number of bathrooms from text"""
    if not text:
        return None
    
    # Common patterns
    patterns = [
        r'(\d+(?:\.\d+)?)\s*bath',  # 2.5 bath
        r'(\d+(?:\.\d+)?)\s*ba',    # 2.5 ba
        r'(\d+(?:\.\d+)?)\s*bathroom',  # 2.5 bathroom
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                continue
    
    return None

def calculate_match_score(property: RentalProperty, preferences: UserPreferences) -> float:
    """
    Calculate how well a property matches user preferences
    
    Returns:
        Score between 0.0 and 1.0, where 1.0 is perfect match
    """
    score = 0.0
    weights = APP_SETTINGS
    
    # Rail proximity score (40% weight)
    if property.distance_to_rail_miles is not None:
        if property.distance_to_rail_miles <= preferences.max_rail_distance_miles:
            rail_score = 1.0 - (property.distance_to_rail_miles / preferences.max_rail_distance_miles)
            score += rail_score * weights['rail_proximity_weight']
        else:
            # Still give some points for being close, but reduce score
            rail_score = max(0, 1.0 - (property.distance_to_rail_miles / 10.0))  # 10 miles max
            score += rail_score * weights['rail_proximity_weight'] * 0.5
    
    # Price score (30% weight)
    if preferences.price_min is not None or preferences.price_max is not None:
        price_score = 1.0
        if preferences.price_min is not None and property.price < preferences.price_min:
            price_score = max(0.1, 1.0 - ((preferences.price_min - property.price) / preferences.price_min))
        elif preferences.price_max is not None and property.price > preferences.price_max:
            price_score = max(0.1, 1.0 - ((property.price - preferences.price_max) / preferences.price_max))
        score += price_score * weights['price_weight']
    
    # Bedrooms score (15% weight)
    if preferences.bedrooms_min is not None:
        if property.bedrooms >= preferences.bedrooms_min:
            bedroom_score = 1.0
        else:
            bedroom_score = max(0.1, property.bedrooms / preferences.bedrooms_min)
        score += bedroom_score * weights['bedrooms_weight']
    
    # Bathrooms score (15% weight)
    if preferences.bathrooms_min is not None:
        if property.bathrooms >= preferences.bathrooms_min:
            bathroom_score = 1.0
        else:
            bathroom_score = max(0.1, property.bathrooms / preferences.bathrooms_min)
        score += bathroom_score * weights['bathrooms_weight']
    
    return min(1.0, score)

def sort_properties_by_score(properties: List[RentalProperty], preferences: UserPreferences) -> List[RentalProperty]:
    """Sort properties by match score (highest first)"""
    # Calculate scores for all properties
    for prop in properties:
        prop.match_score = calculate_match_score(prop, preferences)
    
    # Sort by score (highest first)
    return sorted(properties, key=lambda x: x.match_score, reverse=True)

def filter_properties(properties: List[RentalProperty], preferences: UserPreferences) -> List[RentalProperty]:
    """Filter properties based on user preferences"""
    filtered = []
    
    for prop in properties:
        # Basic filters
        if preferences.price_min and prop.price < preferences.price_min:
            continue
        if preferences.price_max and prop.price > preferences.price_max:
            continue
        if preferences.bedrooms_min and prop.bedrooms < preferences.bedrooms_min:
            continue
        if preferences.bathrooms_min and prop.bathrooms < preferences.bathrooms_min:
            continue
        
        # Rail proximity filter
        if preferences.max_rail_distance_miles and prop.distance_to_rail_miles:
            if prop.distance_to_rail_miles > preferences.max_rail_distance_miles:
                continue
        
        filtered.append(prop)
    
    return filtered

def create_property_summary(property: RentalProperty) -> Dict[str, Any]:
    """Create a summary of property for display"""
    return {
        'id': property.id,
        'title': property.title,
        'address': f"{property.address}, {property.city}, {property.state} {property.zip_code}",
        'price': f"${property.price:,.0f}/month",
        'bedrooms': f"{property.bedrooms} bed",
        'bathrooms': f"{property.bathrooms} bath",
        'rail_info': f"{property.nearest_rail_station} ({property.nearest_rail_line} line) - {property.distance_to_rail_miles:.1f} miles" if property.nearest_rail_station else "No rail station nearby",
        'match_score': f"{property.match_score:.1%}",
        'source': property.source_website,
        'url': property.source_url
    }

def validate_address(address: str) -> bool:
    """Basic validation for Denver metro addresses"""
    if not address:
        return False
    
    # Check for common Denver area indicators
    denver_indicators = ['denver', 'aurora', 'lakewood', 'westminster', 'arvada', 'englewood', 'littleton']
    address_lower = address.lower()
    
    return any(indicator in address_lower for indicator in denver_indicators)

def format_price_range(min_price: Optional[float], max_price: Optional[float]) -> str:
    """Format price range for display"""
    if min_price and max_price:
        return f"${min_price:,.0f} - ${max_price:,.0f}/month"
    elif min_price:
        return f"${min_price:,.0f}+/month"
    elif max_price:
        return f"Up to ${max_price:,.0f}/month"
    else:
        return "Any price"
