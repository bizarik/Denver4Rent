"""
Denver4Rent - Streamlit Web Application
Find rental homes near Denver RTD rail stations
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import folium
from streamlit_folium import folium_static

from models import UserPreferences
from search_engine import Denver4RentSearchEngine
from config import RTD_RAIL_LINES, APP_SETTINGS

# Page configuration
st.set_page_config(
    page_title="Denver4Rent - Find Homes Near RTD Rail",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'search_engine' not in st.session_state:
    st.session_state.search_engine = Denver4RentSearchEngine()

if 'search_results' not in st.session_state:
    st.session_state.search_results = None

if 'current_preferences' not in st.session_state:
    st.session_state.current_preferences = None

if 'comparison_list' not in st.session_state:
    st.session_state.comparison_list = []

if 'favorites' not in st.session_state:
    st.session_state.favorites = []

def main():
    """Main application function"""
    
    # Header
    st.title("🏠 Denver4Rent")
    st.markdown("### Find Your Perfect Rental Home Near Denver RTD Rail Stations")
    st.markdown("---")
    
    # Sidebar for user preferences
    with st.sidebar:
        st.header("🔍 Search Preferences")
        
        # Price range
        st.subheader("💰 Price Range")
        price_option = st.selectbox(
            "Price Range Type",
            ["Any Price", "Less than $___", "Greater than $___", "Between $___ and $___"]
        )
        
        price_min, price_max = None, None
        
        if price_option == "Less than $___":
            price_max = st.number_input("Maximum Price ($/month)", min_value=500, max_value=10000, value=2000, step=100)
        elif price_option == "Greater than $___":
            price_min = st.number_input("Minimum Price ($/month)", min_value=500, max_value=10000, value=1500, step=100)
        elif price_option == "Between $___ and $___":
            price_min = st.number_input("Minimum Price ($/month)", min_value=500, max_value=10000, value=1500, step=100)
            price_max = st.number_input("Maximum Price ($/month)", min_value=500, max_value=10000, value=3000, step=100)
        
        # Bedrooms and bathrooms
        st.subheader("🏠 Property Details")
        bedrooms_min = st.number_input("Minimum Bedrooms", min_value=1, max_value=6, value=2)
        bathrooms_min = st.number_input("Minimum Bathrooms", min_value=1.0, max_value=5.0, value=1.5, step=0.5)
        
        # Rail proximity
        st.subheader("🚆 Rail Proximity")
        max_rail_distance = st.slider(
            "Maximum Distance to Rail Station (miles)",
            min_value=0.5,
            max_value=10.0,
            value=2.0,
            step=0.5
        )
        
        # Preferred rail lines
        st.subheader("🚇 Preferred Rail Lines")
        rail_line_options = list(RTD_RAIL_LINES.keys())
        preferred_rail_lines = st.multiselect(
            "Select preferred rail lines (optional)",
            rail_line_options,
            default=rail_line_options[:3]
        )
        
        # Property type
        property_type = st.selectbox(
            "Property Type",
            ["house", "duplex", "townhouse"],
            index=0
        )
        
        # Additional preferences
        st.subheader("✨ Additional Preferences")
        pet_friendly = st.checkbox("Pet Friendly")
        furnished = st.checkbox("Furnished")
        
        # Scraper configuration
        st.markdown("---")
        st.subheader("🤖 Scraper Settings")
        st.write("Configure which property websites to search:")
        
        # Mock scraper (always enabled for testing)
        mock_enabled = st.checkbox("Mock Data (Testing)", value=True, disabled=True)
        
        # Real scrapers
        craigslist_enabled = st.checkbox("Craigslist", value=True)
        redfin_enabled = st.checkbox("Redfin", value=True)
        zillow_enabled = st.checkbox("Zillow", value=True)
        
        # Update scraper configuration
        if 'scraper_config' not in st.session_state:
            st.session_state.scraper_config = {
                'mock': {'enabled': True},
                'craigslist': {'enabled': True},
                'redfin': {'enabled': True},
                'zillow': {'enabled': True}
            }
        
        # Update configuration based on user selection
        st.session_state.scraper_config['craigslist']['enabled'] = craigslist_enabled
        st.session_state.scraper_config['redfin']['enabled'] = redfin_enabled
        st.session_state.scraper_config['zillow']['enabled'] = zillow_enabled
        
        # Warning about real scrapers
        if any([craigslist_enabled, redfin_enabled, zillow_enabled]):
            st.info("⚠️ Real scrapers may take longer and could be blocked by websites. Use responsibly!")
        
        # Search button
        st.markdown("---")
        search_button = st.button("🔍 Search Properties", type="primary", use_container_width=True)
        
        # Export options
        if st.session_state.search_results:
            st.markdown("---")
            st.subheader("📊 Export Results")
            export_format = st.selectbox("Export Format", ["CSV", "JSON"])
            if st.button("📥 Export", use_container_width=True):
                export_results(export_format.lower())
        
        # Favorites section
        st.markdown("---")
        st.subheader("❤️ Favorites")
        if st.session_state.favorites:
            st.write(f"You have {len(st.session_state.favorites)} favorite properties")
            if st.button("👁️ View Favorites", use_container_width=True):
                st.session_state.show_favorites = True
        else:
            st.write("No favorite properties yet")
            st.write("Click the ❤️ button on any property to add it to favorites")
    
    # Main content area
    if search_button:
        # Create user preferences
        preferences = UserPreferences(
            price_min=price_min,
            price_max=price_max,
            bedrooms_min=bedrooms_min,
            bathrooms_min=bathrooms_min,
            max_rail_distance_miles=max_rail_distance,
            preferred_rail_lines=preferred_rail_lines,
            property_type=property_type,
            pet_friendly=pet_friendly if pet_friendly else None,
            furnished=furnished if furnished else None
        )
        
        st.session_state.current_preferences = preferences
        
        # Show search progress
        with st.spinner("🔍 Searching for properties..."):
            # Update search engine scrapers based on user configuration
            active_scrapers = {}
            if st.session_state.scraper_config['mock']['enabled']:
                active_scrapers['mock'] = st.session_state.search_engine.scrapers.get('mock')
            if st.session_state.scraper_config['craigslist']['enabled']:
                active_scrapers['craigslist'] = st.session_state.search_engine.scrapers.get('craigslist')
            if st.session_state.scraper_config['redfin']['enabled']:
                active_scrapers['redfin'] = st.session_state.search_engine.scrapers.get('redfin')
            if st.session_state.scraper_config['zillow']['enabled']:
                active_scrapers['zillow'] = st.session_state.search_engine.scrapers.get('zillow')
            
            # Update search engine with active scrapers
            st.session_state.search_engine.scrapers = active_scrapers
            
            search_results = st.session_state.search_engine.search_properties(preferences)
            st.session_state.search_results = search_results
        
        st.success(f"✅ Search completed! Found {len(search_results.properties)} properties.")
    
    # Display results
    if st.session_state.search_results:
        display_search_results(st.session_state.search_results)
    
    # Show property comparison
    if st.session_state.comparison_list:
        display_property_comparison()
    
    # Show favorites
    if st.session_state.get('show_favorites', False):
        display_favorites()
    
    # Show RTD rail map
    if st.session_state.search_results and st.session_state.search_results.properties:
        display_rail_map(st.session_state.search_results.properties)
    
    # Show search summary
    if st.session_state.search_results:
        display_search_summary(st.session_state.search_results)

def display_search_results(search_results):
    """Display search results in a table"""
    st.header("🏠 Search Results")
    
    if not search_results.properties:
        st.info("No properties found matching your criteria. Try adjusting your search preferences.")
        return
    
    # Add comparison functionality
    st.subheader("📊 Compare Properties")
    st.write("Select properties to compare by checking the boxes below:")
    
    # Create DataFrame for display with comparison checkboxes
    data = []
    for i, prop in enumerate(search_results.properties):
        # Add comparison checkbox
        if st.checkbox(f"Compare {prop.title[:30]}...", key=f"compare_{i}"):
            if prop not in st.session_state.comparison_list:
                st.session_state.comparison_list.append(prop)
                st.success(f"Added {prop.title[:30]}... to comparison")
        else:
            if prop in st.session_state.comparison_list:
                st.session_state.comparison_list.remove(prop)
                st.info(f"Removed {prop.title[:30]}... from comparison")
        
        data.append({
            'Title': prop.title,
            'Address': f"{prop.address}, {prop.city}, {prop.state}",
            'Price': f"${prop.price:,.0f}/month",
            'Bedrooms': prop.bedrooms,
            'Bathrooms': prop.bathrooms,
            'Rail Station': prop.nearest_rail_station or "N/A",
            'Rail Line': prop.nearest_rail_line or "N/A",
            'Distance to Rail': f"{prop.distance_to_rail_miles:.1f} mi" if prop.distance_to_rail_miles else "N/A",
            'Match Score': f"{prop.match_score:.1%}",
            'Source': prop.source_website
        })
    
    df = pd.DataFrame(data)
    
    # Display table with sorting
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )
    
    # Property details expander
    st.subheader("📋 Property Details")
    for i, prop in enumerate(search_results.properties[:5]):  # Show first 5
        with st.expander(f"{prop.title} - {prop.address}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Price:** {prop.price}")
                st.write(f"**Bedrooms:** {prop.bedrooms}")
                st.write(f"**Bathrooms:** {prop.bathrooms}")
                if prop.square_feet:
                    st.write(f"**Square Feet:** {prop.square_feet}")
            
            with col2:
                st.write(f"**Rail Station:** {prop.nearest_rail_station or 'N/A'}")
                st.write(f"**Rail Line:** {prop.nearest_rail_line or 'N/A'}")
                st.write(f"**Distance:** {prop.distance_to_rail_miles:.1f} miles" if prop.distance_to_rail_miles else "**Distance:** N/A")
                st.write(f"**Match Score:** {prop.match_score:.1%}")
            
            if prop.description:
                st.write("**Description:**")
                st.write(prop.description[:300] + "..." if len(prop.description) > 300 else prop.description)
            
            # Add favorite button
            col1, col2 = st.columns(2)
            with col1:
                if prop.source_url:
                    st.markdown(f"[View Original Listing]({prop.source_url})")
            
            with col2:
                if prop in st.session_state.favorites:
                    if st.button("💔 Remove from Favorites", key=f"unfavorite_{i}"):
                        st.session_state.favorites.remove(prop)
                        st.rerun()
                else:
                    if st.button("❤️ Add to Favorites", key=f"favorite_{i}"):
                        st.session_state.favorites.append(prop)
                        st.rerun()

def display_rail_map(properties):
    """Display interactive map with properties and rail stations"""
    st.header("🗺️ Property Locations & RTD Rail Stations")
    
    # Create map centered on Denver
    m = folium.Map(
        location=[39.7392, -104.9903],
        zoom_start=10,
        tiles='OpenStreetMap'
    )
    
    # Add RTD rail stations
    for line_code, line_data in RTD_RAIL_LINES.items():
        for station in line_data['stations']:
            folium.Marker(
                [station['lat'], station['lng']],
                popup=f"<b>{station['name']}</b><br>{line_code} Line",
                icon=folium.Icon(color='blue', icon='train', prefix='fa'),
                tooltip=f"{station['name']} ({line_code} line)"
            ).add_to(m)
    
    # Add properties
    for prop in properties:
        if prop.latitude and prop.longitude:
            # Color code by rail proximity
            if prop.distance_to_rail_miles and prop.distance_to_rail_miles <= 1.0:
                color = 'green'  # Very close
            elif prop.distance_to_rail_miles and prop.distance_to_rail_miles <= 2.0:
                color = 'orange'  # Close
            else:
                color = 'red'  # Far
            
            folium.Marker(
                [prop.latitude, prop.longitude],
                popup=f"""
                <b>{prop.title}</b><br>
                {prop.address}<br>
                ${prop.price:,.0f}/month<br>
                {prop.bedrooms} bed, {prop.bathrooms} bath<br>
                {prop.nearest_rail_station or 'No rail station nearby'}
                """,
                icon=folium.Icon(color=color, icon='home', prefix='fa'),
                tooltip=f"${prop.price:,.0f}/month - {prop.bedrooms} bed"
            ).add_to(m)
    
    # Display map
    folium_static(m, width=800, height=600)

def display_property_comparison():
    """Display property comparison table"""
    st.header("📊 Property Comparison")
    
    if not st.session_state.comparison_list:
        return
    
    # Clear comparison button
    if st.button("🗑️ Clear All Comparisons"):
        st.session_state.comparison_list.clear()
        st.rerun()
    
    # Create comparison table
    comparison_data = []
    for prop in st.session_state.comparison_list:
        comparison_data.append({
            'Property': prop.title[:40] + "..." if len(prop.title) > 40 else prop.title,
            'Address': f"{prop.address}, {prop.city}, {prop.state}",
            'Price': f"${prop.price:,.0f}/month",
            'Bedrooms': prop.bedrooms,
            'Bathrooms': prop.bathrooms,
            'Square Feet': prop.square_feet or "N/A",
            'Rail Station': prop.nearest_rail_station or "N/A",
            'Rail Line': prop.nearest_rail_line or "N/A",
            'Distance to Rail': f"{prop.distance_to_rail_miles:.1f} mi" if prop.distance_to_rail_miles else "N/A",
            'Match Score': f"{prop.match_score:.1%}",
            'Source': prop.source_website,
            'Actions': f"[View]({prop.source_url})" if prop.source_url else "N/A"
        })
    
    df = pd.DataFrame(comparison_data)
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    # Comparison charts
    if len(st.session_state.comparison_list) >= 2:
        st.subheader("📈 Comparison Charts")
        
        # Price comparison
        prices = [p.price for p in st.session_state.comparison_list]
        labels = [p.title[:20] + "..." for p in st.session_state.comparison_list]
        
        fig = px.bar(
            x=labels,
            y=prices,
            title="Price Comparison",
            labels={'x': 'Property', 'y': 'Price ($/month)'}
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Rail proximity comparison
        rail_distances = [p.distance_to_rail_miles for p in st.session_state.comparison_list if p.distance_to_rail_miles]
        rail_labels = [p.title[:20] + "..." for p in st.session_state.comparison_list if p.distance_to_rail_miles]
        
        if rail_distances:
            fig = px.bar(
                x=rail_labels,
                y=rail_distances,
                title="Distance to Rail Comparison",
                labels={'x': 'Property', 'y': 'Distance (miles)'}
            )
            st.plotly_chart(fig, use_container_width=True)

def display_favorites():
    """Display favorite properties"""
    st.header("❤️ Favorite Properties")
    
    if not st.session_state.favorites:
        st.info("No favorite properties yet. Search for properties and click the ❤️ button to add them to favorites.")
        return
    
    # Clear all favorites button
    if st.button("🗑️ Clear All Favorites"):
        st.session_state.favorites.clear()
        st.rerun()
    
    # Display favorites in a table
    favorites_data = []
    for i, prop in enumerate(st.session_state.favorites):
        favorites_data.append({
            'Property': prop.title[:40] + "..." if len(prop.title) > 40 else prop.title,
            'Address': f"{prop.address}, {prop.city}, {prop.state}",
            'Price': f"${prop.price:,.0f}/month",
            'Bedrooms': prop.bedrooms,
            'Bathrooms': prop.bathrooms,
            'Rail Station': prop.nearest_rail_station or "N/A",
            'Distance to Rail': f"{prop.distance_to_rail_miles:.1f} mi" if prop.distance_to_rail_miles else "N/A",
            'Match Score': f"{prop.match_score:.1%}",
            'Source': prop.source_website,
            'Actions': f"[View]({prop.source_url})" if prop.source_url else "N/A"
        })
    
    df = pd.DataFrame(favorites_data)
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    # Show favorite properties on map
    st.subheader("🗺️ Favorite Properties Map")
    if st.session_state.favorites:
        m = folium.Map(
            location=[39.7392, -104.9903],
            zoom_start=10,
            tiles='OpenStreetMap'
        )
        
        # Add RTD rail stations
        for line_code, line_data in RTD_RAIL_LINES.items():
            for station in line_data['stations']:
                folium.Marker(
                    [station['lat'], station['lng']],
                    popup=f"<b>{station['name']}</b><br>{line_code} Line",
                    icon=folium.Icon(color='blue', icon='train', prefix='fa'),
                    tooltip=f"{station['name']} ({line_code} line)"
                ).add_to(m)
        
        # Add favorite properties
        for prop in st.session_state.favorites:
            if prop.latitude and prop.longitude:
                folium.Marker(
                    [prop.latitude, prop.longitude],
                    popup=f"""
                    <b>{prop.title}</b><br>
                    {prop.address}<br>
                    ${prop.price:,.0f}/month<br>
                    {prop.bedrooms} bed, {prop.bathrooms} bath<br>
                    ❤️ Favorite
                    """,
                    icon=folium.Icon(color='red', icon='heart', prefix='fa'),
                    tooltip=f"❤️ {prop.title[:30]}..."
                ).add_to(m)
        
        folium_static(m, width=800, height=600)

def display_search_summary(search_results):
    """Display search summary and statistics"""
    st.header("📊 Search Summary")
    
    summary = st.session_state.search_engine.get_search_summary(search_results)
    
    if summary.get('message'):
        st.info(summary['message'])
        return
    
    # Statistics in columns
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Properties", summary['total_properties'])
        st.metric("Search Duration", summary['search_duration'])
    
    with col2:
        price_stats = summary['price_statistics']
        st.metric("Average Price", f"${price_stats['avg']:,.0f}/month")
        st.metric("Price Range", f"${price_stats['min']:,.0f} - ${price_stats['max']:,.0f}")
    
    with col3:
        rail_stats = summary['rail_proximity_statistics']
        st.metric("Properties Near Rail", rail_stats['near_rail'])
        st.metric("Avg Distance to Rail", f"{rail_stats['avg']:.1f} miles")
    
    # Charts
    st.subheader("📈 Price Distribution")
    if search_results.properties:
        prices = [p.price for p in search_results.properties if p.price]
        if prices:
            fig = px.histogram(
                x=prices,
                nbins=20,
                title="Rental Price Distribution",
                labels={'x': 'Price ($/month)', 'y': 'Number of Properties'}
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Rail proximity chart
    st.subheader("🚆 Rail Proximity Analysis")
    if search_results.properties:
        rail_distances = [p.distance_to_rail_miles for p in search_results.properties if p.distance_to_rail_miles]
        if rail_distances:
            fig = px.histogram(
                x=rail_distances,
                nbins=15,
                title="Distance to Nearest Rail Station",
                labels={'x': 'Distance (miles)', 'y': 'Number of Properties'}
            )
            st.plotly_chart(fig, use_container_width=True)

def export_results(format_type):
    """Export search results"""
    if not st.session_state.search_results:
        st.error("No results to export")
        return
    
    try:
        result = st.session_state.search_engine.export_results(
            st.session_state.search_results, 
            format_type
        )
        st.success(result)
    except Exception as e:
        st.error(f"Export failed: {e}")

def display_rtd_info():
    """Display RTD rail system information"""
    st.sidebar.markdown("---")
    st.sidebar.subheader("🚇 RTD Rail Lines")
    
    for line_code, line_data in RTD_RAIL_LINES.items():
        with st.sidebar.expander(f"{line_code} Line"):
            st.write(f"**Route:** {line_data['name']}")
            st.write(f"**Stations:** {len(line_data['stations'])}")
            
            # Show first few stations
            station_names = [s['name'] for s in line_data['stations'][:3]]
            st.write(f"**Key Stations:** {', '.join(station_names)}")
            if len(line_data['stations']) > 3:
                st.write(f"... and {len(line_data['stations']) - 3} more")

if __name__ == "__main__":
    # Add RTD info to sidebar
    display_rtd_info()
    
    # Run main app
    main()
