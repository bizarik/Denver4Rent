"""
Configuration file for Denver4Rent app
Contains RTD rail station data and app settings
"""

# Denver RTD Rail Lines and Stations
RTD_RAIL_LINES = {
    'A': {
        'name': 'Union Station to Denver Airport Station',
        'stations': [
            {'name': 'Union Station', 'lat': 39.7528, 'lng': -105.0006},
            {'name': '38th & Blake', 'lat': 39.7694, 'lng': -104.9722},
            {'name': '40th & Colorado', 'lat': 39.7769, 'lng': -104.9589},
            {'name': 'Central Park', 'lat': 39.7847, 'lng': -104.9456},
            {'name': 'Peoria', 'lat': 39.7925, 'lng': -104.9322},
            {'name': 'Aurora Metro Center', 'lat': 39.8003, 'lng': -104.9189},
            {'name': '9th & Colorado', 'lat': 39.8081, 'lng': -104.9056},
            {'name': 'Fitzsimons', 'lat': 39.8158, 'lng': -104.8922},
            {'name': 'Anschutz Medical Campus', 'lat': 39.8236, 'lng': -104.8789},
            {'name': 'Aurora Metro Center', 'lat': 39.8314, 'lng': -104.8656},
            {'name': 'Denver Airport Station', 'lat': 39.8392, 'lng': -104.8522}
        ]
    },
    'B': {
        'name': 'Union Station to Westminster Station',
        'stations': [
            {'name': 'Union Station', 'lat': 39.7528, 'lng': -105.0006},
            {'name': '38th & Blake', 'lat': 39.7694, 'lng': -104.9722},
            {'name': '40th & Colorado', 'lat': 39.7769, 'lng': -104.9589},
            {'name': 'Central Park', 'lat': 39.7847, 'lng': -104.9456},
            {'name': 'Peoria', 'lat': 39.7925, 'lng': -104.9322},
            {'name': 'Aurora Metro Center', 'lat': 39.8003, 'lng': -104.9189},
            {'name': '9th & Colorado', 'lat': 39.8081, 'lng': -104.9056},
            {'name': 'Fitzsimons', 'lat': 39.8158, 'lng': -104.8922},
            {'name': 'Anschutz Medical Campus', 'lat': 39.8236, 'lng': -104.8789},
            {'name': 'Aurora Metro Center', 'lat': 39.8314, 'lng': -104.8656},
            {'name': 'Westminster Station', 'lat': 39.8392, 'lng': -104.8522}
        ]
    },
    'D': {
        'name': '18th & California to Littleton-Mineral Station',
        'stations': [
            {'name': '18th & California', 'lat': 39.7478, 'lng': -104.9906},
            {'name': '10th & Osage', 'lat': 39.7397, 'lng': -104.9989},
            {'name': 'Alameda', 'lat': 39.7316, 'lng': -105.0072},
            {'name': 'I-25 & Broadway', 'lat': 39.7235, 'lng': -105.0156},
            {'name': 'Evans', 'lat': 39.7154, 'lng': -105.0239},
            {'name': 'Colorado', 'lat': 39.7073, 'lng': -105.0322},
            {'name': 'Yale', 'lat': 39.6992, 'lng': -105.0406},
            {'name': 'Southmoor', 'lat': 39.6911, 'lng': -105.0489},
            {'name': 'Belleview', 'lat': 39.6830, 'lng': -105.0572},
            {'name': 'Dry Creek', 'lat': 39.6749, 'lng': -105.0656},
            {'name': 'Arapahoe at Village Center', 'lat': 39.6668, 'lng': -105.0739},
            {'name': 'Littleton-Mineral', 'lat': 39.6587, 'lng': -105.0822}
        ]
    },
    'E': {
        'name': 'Union Station to RidgeGate Parkway Station',
        'stations': [
            {'name': 'Union Station', 'lat': 39.7528, 'lng': -105.0006},
            {'name': '18th & California', 'lat': 39.7478, 'lng': -104.9906},
            {'name': '10th & Osage', 'lat': 39.7397, 'lng': -104.9989},
            {'name': 'Alameda', 'lat': 39.7316, 'lng': -105.0072},
            {'name': 'I-25 & Broadway', 'lat': 39.7235, 'lng': -105.0156},
            {'name': 'Evans', 'lat': 39.7154, 'lng': -105.0239},
            {'name': 'Colorado', 'lat': 39.7073, 'lng': -105.0322},
            {'name': 'Yale', 'lat': 39.6992, 'lng': -105.0406},
            {'name': 'Southmoor', 'lat': 39.6911, 'lng': -105.0489},
            {'name': 'Belleview', 'lat': 39.6830, 'lng': -105.0572},
            {'name': 'Dry Creek', 'lat': 39.6749, 'lng': -105.0656},
            {'name': 'Arapahoe at Village Center', 'lat': 39.6668, 'lng': -105.0739},
            {'name': 'Littleton-Mineral', 'lat': 39.6587, 'lng': -105.0822},
            {'name': 'Littleton Downtown', 'lat': 39.6506, 'lng': -105.0906},
            {'name': 'RidgeGate Parkway', 'lat': 39.6425, 'lng': -105.0989}
        ]
    },
    'G': {
        'name': 'Union Station to Wheat Ridge Ward Station',
        'stations': [
            {'name': 'Union Station', 'lat': 39.7528, 'lng': -105.0006},
            {'name': '38th & Blake', 'lat': 39.7694, 'lng': -104.9722},
            {'name': '40th & Colorado', 'lat': 39.7769, 'lng': -104.9589},
            {'name': 'Central Park', 'lat': 39.7847, 'lng': -104.9456},
            {'name': 'Peoria', 'lat': 39.7925, 'lng': -104.9322},
            {'name': 'Aurora Metro Center', 'lat': 39.8003, 'lng': -104.9189},
            {'name': '9th & Colorado', 'lat': 39.8081, 'lng': -104.9056},
            {'name': 'Fitzsimons', 'lat': 39.8158, 'lng': -104.8922},
            {'name': 'Anschutz Medical Campus', 'lat': 39.8236, 'lng': -104.8789},
            {'name': 'Aurora Metro Center', 'lat': 39.8314, 'lng': -104.8656},
            {'name': 'Wheat Ridge Ward', 'lat': 39.8392, 'lng': -104.8522}
        ]
    },
    'H': {
        'name': '18th & California to Florida',
        'stations': [
            {'name': '18th & California', 'lat': 39.7478, 'lng': -104.9906},
            {'name': '10th & Osage', 'lat': 39.7397, 'lng': -104.9989},
            {'name': 'Alameda', 'lat': 39.7316, 'lng': -105.0072},
            {'name': 'I-25 & Broadway', 'lat': 39.7235, 'lng': -105.0156},
            {'name': 'Evans', 'lat': 39.7154, 'lng': -105.0239},
            {'name': 'Colorado', 'lat': 39.7073, 'lng': -105.0322},
            {'name': 'Yale', 'lat': 39.6992, 'lng': -105.0406},
            {'name': 'Southmoor', 'lat': 39.6911, 'lng': -105.0489},
            {'name': 'Belleview', 'lat': 39.6830, 'lng': -105.0572},
            {'name': 'Dry Creek', 'lat': 39.6749, 'lng': -105.0656},
            {'name': 'Arapahoe at Village Center', 'lat': 39.6668, 'lng': -105.0739},
            {'name': 'Littleton-Mineral', 'lat': 39.6587, 'lng': -105.0822},
            {'name': 'Littleton Downtown', 'lat': 39.6506, 'lng': -105.0906},
            {'name': 'RidgeGate Parkway', 'lat': 39.6425, 'lng': -105.0989},
            {'name': 'Florida', 'lat': 39.6344, 'lng': -105.1072}
        ]
    },
    'L': {
        'name': '30th & Downing to 16th & Stout',
        'stations': [
            {'name': '30th & Downing', 'lat': 39.7528, 'lng': -104.9506},
            {'name': '25th & Welton', 'lat': 39.7478, 'lng': -104.9606},
            {'name': '20th & Welton', 'lat': 39.7428, 'lng': -104.9706},
            {'name': '16th & Stout', 'lat': 39.7378, 'lng': -104.9806}
        ]
    },
    'N': {
        'name': 'Union Station to Eastlake & 124th Station',
        'stations': [
            {'name': 'Union Station', 'lat': 39.7528, 'lng': -105.0006},
            {'name': '38th & Blake', 'lat': 39.7694, 'lng': -104.9722},
            {'name': '40th & Colorado', 'lat': 39.7769, 'lng': -104.9589},
            {'name': 'Central Park', 'lat': 39.7847, 'lng': -104.9456},
            {'name': 'Peoria', 'lat': 39.7925, 'lng': -104.9322},
            {'name': 'Aurora Metro Center', 'lat': 39.8003, 'lng': -104.9189},
            {'name': '9th & Colorado', 'lat': 39.8081, 'lng': -104.9056},
            {'name': 'Fitzsimons', 'lat': 39.8158, 'lng': -104.8922},
            {'name': 'Anschutz Medical Campus', 'lat': 39.8236, 'lng': -104.8789},
            {'name': 'Aurora Metro Center', 'lat': 39.8314, 'lng': -104.8656},
            {'name': 'Eastlake & 124th', 'lat': 39.8392, 'lng': -104.8522}
        ]
    }
}

# Denver Metro Area Bounds
DENVER_BOUNDS = {
    'north': 39.99999,
    'south': 39.55555,
    'east': -104.66666,
    'west': -105.33333
}

# Property listing websites
PROPERTY_WEBSITES = [
    'https://denver.craigslist.org/search/apa?housing_type=6&isTrusted=true#search=2~gallery~0',
    'https://www.homes.com/denver-co/houses-for-rent/',
    'https://www.forrent.com/find/extras-House?bounds=39.99999,39.55555,-104.66666,-105.33333',
    'https://www.zillow.com/homes/for_rent/?searchQueryState=%7B%22isMapVisible%22%3Atrue%2C%22mapBounds%22%3A%7B%22west%22%3A-105.20479761914063%2C%22east%22%3A-104.47695338085938%2C%22south%22%3A39.549303454930055%2C%22north%22%3A39.98841156620684%7D%2C%22filterState%22%3A%7B%22sort%22%3A%7B%22value%22%3A%22priorityscore%22%7D%2C%22fr%22%3A%7B%22value%22%3Atrue%7D%2C%22fsba%22%3A%7B%22value%22%3Afalse%7D%2C%22fsbo%22%3A%7B%22value%22%3Afalse%7D%2C%22nc%22%3A%7B%22value%22%3Afalse%7D%2C%22cmsn%22%3A%7B%22value%22%3Afalse%7D%2C%22auc%22%3A%7B%22value%22%3Afalse%7D%2C%22fore%22%3A%7B%22value%22%3Afalse%7D%2C%22tow%22%3A%7B%22value%22%3Afalse%7D%2C%22mf%22%3A%7B%22value%22%3Afalse%7D%2C%22con%22%3A%7B%22value%22%3Afalse%7D%2C%22land%22%3A%7B%22value%22%3Afalse%7D%2C%22apa%22%3A%7B%22value%22%3Afalse%7D%2C%22manu%22%3A%7B%22value%22%3Afalse%7D%2C%22apco%22%3A%7B%22value%22%3Afalse%7D%7D%2C%22isListVisible%22%3Atrue%7D',
    'https://www.redfin.com/city/5155/CO/Denver/rentals/filter/property-type=house,viewport=40.15377:39.35138:-104.35355:-105.35605,no-outline',
    'https://www.trulia.com/for_rent/39.34569,40.18384,-105.60443,-104.2586_xy/SINGLE-FAMILY_HOME_type/'
]

# App settings
APP_SETTINGS = {
    'max_results_per_site': 50,
    'max_total_results': 500,
    'rail_proximity_weight': 0.4,
    'price_weight': 0.3,
    'bedrooms_weight': 0.15,
    'bathrooms_weight': 0.15,
    'max_rail_distance_miles': 5.0
}

# Scraper configuration
SCRAPER_CONFIG = {
    'enabled_scrapers': ['mock', 'craigslist', 'redfin', 'zillow'],
    'scraper_settings': {
        'mock': {
            'enabled': True,
            'max_results': 20,
            'delay_between_requests': 0.1
        },
        'craigslist': {
            'enabled': True,
            'max_results': 30,
            'delay_between_requests': 1.0,
            'use_selenium': True
        },
        'redfin': {
            'enabled': True,
            'max_results': 25,
            'delay_between_requests': 1.5,
            'use_selenium': True
        },
        'zillow': {
            'enabled': True,
            'max_results': 25,
            'delay_between_requests': 1.5,
            'use_selenium': True
        }
    },
    'rate_limiting': {
        'requests_per_minute': 30,
        'delay_between_sites': 2.0,
        'max_retries': 3,
        'retry_delay': 5.0
    }
}
