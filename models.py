"""
Data models for Denver4Rent app
"""

from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid

@dataclass
class UserPreferences:
    """User preferences for rental search"""
    price_min: Optional[float] = None
    price_max: Optional[float] = None
    bedrooms_min: Optional[int] = None
    bathrooms_min: Optional[float] = None
    max_rail_distance_miles: float = 5.0
    preferred_rail_lines: Optional[List[str]] = None
    property_type: str = "house"  # house, duplex, townhouse
    amenities: Optional[List[str]] = None
    pet_friendly: Optional[bool] = None
    furnished: Optional[bool] = None
    
    def __post_init__(self):
        if self.amenities is None:
            self.amenities = []
        if self.preferred_rail_lines is None:
            self.preferred_rail_lines = []

@dataclass
class RentalProperty:
    """Rental property listing"""
    id: str
    title: str
    address: str
    city: str
    state: str
    zip_code: str
    price: float
    bedrooms: int
    bathrooms: float
    square_feet: Optional[int] = None
    property_type: str = "house"
    description: str = ""
    amenities: List[str] = None
    pet_friendly: Optional[bool] = None
    furnished: Optional[bool] = None
    available_date: Optional[str] = None
    lease_terms: Optional[str] = None
    
    # Location data
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    
    # Rail proximity data
    nearest_rail_station: Optional[str] = None
    nearest_rail_line: Optional[str] = None
    distance_to_rail_miles: Optional[float] = None
    
    # Source information
    source_website: str = ""
    source_url: str = ""
    listing_id: Optional[str] = None
    
    # Metadata
    scraped_at: datetime = None
    last_updated: Optional[str] = None
    
    # Scoring
    match_score: float = 0.0
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.amenities is None:
            self.amenities = []
        if self.scraped_at is None:
            self.scraped_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage/display"""
        return {
            'id': self.id,
            'title': self.title,
            'address': self.address,
            'city': self.city,
            'state': self.state,
            'zip_code': self.zip_code,
            'price': self.price,
            'bedrooms': self.bedrooms,
            'bathrooms': self.bathrooms,
            'square_feet': self.square_feet,
            'property_type': self.property_type,
            'description': self.description,
            'amenities': self.amenities,
            'pet_friendly': self.pet_friendly,
            'furnished': self.furnished,
            'available_date': self.available_date,
            'lease_terms': self.lease_terms,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'nearest_rail_station': self.nearest_rail_station,
            'nearest_rail_line': self.nearest_rail_line,
            'distance_to_rail_miles': self.distance_to_rail_miles,
            'source_website': self.source_website,
            'source_url': self.source_url,
            'listing_id': self.listing_id,
            'scraped_at': self.scraped_at.isoformat() if self.scraped_at else None,
            'last_updated': self.last_updated,
            'match_score': self.match_score
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RentalProperty':
        """Create from dictionary"""
        if 'scraped_at' in data and data['scraped_at']:
            data['scraped_at'] = datetime.fromisoformat(data['scraped_at'])
        return cls(**data)

@dataclass
class SearchResult:
    """Search result with metadata"""
    properties: List[RentalProperty]
    total_found: int
    search_duration: float
    sources_searched: List[str]
    filters_applied: Dict[str, Any]
    
    def __post_init__(self):
        if self.sources_searched is None:
            self.sources_searched = []
        if self.filters_applied is None:
            self.filters_applied = {}

@dataclass
class RailStation:
    """RTD rail station information"""
    name: str
    line: str
    latitude: float
    longitude: float
    address: Optional[str] = None
    amenities: List[str] = None
    
    def __post_init__(self):
        if self.amenities is None:
            self.amenities = []
