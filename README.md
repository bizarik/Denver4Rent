# Denver4Rent 🏠🔍

**Find your perfect rental home in Denver with comprehensive property search across multiple platforms!**

## 🚀 Features

- **🔍 Multi-Source Search**: Search across Craigslist, Redfin, Zillow, and more
- **🗺️ Interactive Maps**: View properties and RTD rail stations on interactive maps
- **🚆 Rail Proximity**: Find homes near RTD rail stations with distance calculations
- **📊 Property Comparison**: Compare multiple properties side-by-side
- **❤️ Favorites Management**: Save and organize your favorite properties
- **📈 Search Analytics**: Detailed statistics and charts of search results
- **📥 Export Options**: Export results to CSV or JSON format
- **⚙️ Customizable Preferences**: Set price, bedrooms, bathrooms, and more

## 🆕 What's New

**Real scrapers are now ACTIVE!** 🎉
- ✅ **Craigslist**: Real rental listings from denver.craigslist.org
- ✅ **Redfin**: Property details from redfin.com
- ✅ **Zillow**: Comprehensive listings from zillow.com
- ✅ **Mock Data**: Still available for testing

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/Denver4Rent.git
   cd Denver4Rent
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Chrome/Chromium** (required for real scrapers):
   - **Windows**: Download from [chrome.google.com](https://chrome.google.com)
   - **macOS**: Download from [chrome.google.com](https://chrome.google.com)
   - **Linux**: `sudo apt install chromium-browser` or equivalent

## 🚀 Usage

### Quick Start
```bash
streamlit run app.py
```

### Scraper Configuration
In the Streamlit sidebar, you can:
- ✅ Enable/disable individual scrapers
- ⚠️ See warnings about real scrapers
- 🔍 Control which sources to search

### Testing Scrapers
```bash
python test_real_scrapers.py
```

## 📋 Requirements

- Python 3.8+
- Chrome/Chromium browser
- Internet connection
- See `requirements.txt` for Python packages

## 🏗️ Architecture

- **`app.py`**: Main Streamlit application
- **`search_engine.py`**: Core search logic and scraper coordination
- **`scrapers/`**: Individual website scrapers
  - `base_scraper.py`: Common scraper functionality
  - `craigslist_scraper.py`: Craigslist Denver rentals
  - `redfin_scraper.py`: Redfin Denver rentals
  - `zillow_scraper.py`: Zillow Denver rentals
  - `mock_scraper.py`: Sample data for testing
- **`models.py`**: Data models and structures
- **`config.py`**: Configuration and settings

## 🛡️ Anti-Blocking Features

- **Rate limiting** with configurable delays
- **User-Agent rotation** using fake-useragent
- **Selenium fallback** when requests fail
- **Retry logic** with exponential backoff
- **Respectful scraping** practices

## ⚠️ Important Notes

- **Use responsibly** - don't overload websites
- **Respect robots.txt** and terms of service
- **Real scrapers are slower** than mock data
- **Some websites may block** automated access
- **Results may vary** based on website changes

## 🧪 Testing

The app includes comprehensive testing:
- **Mock scraper**: Always available for testing
- **Real scrapers**: Test with `test_real_scrapers.py`
- **Unit tests**: Various test files for components

## 📚 Documentation

- **`SCRAPER_README.md`**: Detailed scraper documentation
- **Inline code comments**: Comprehensive code documentation
- **Configuration examples**: In `config.py`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is for educational and personal use. Please respect website terms of service.

## 🆘 Support

If you encounter issues:
1. Check the console for error messages
2. Verify Chrome/Chromium is installed
3. Try disabling problematic scrapers
4. Check the `SCRAPER_README.md` for troubleshooting

---

**Happy House Hunting in Denver! 🏠🔍🚆** 
