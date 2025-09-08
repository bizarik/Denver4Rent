# Denver4Rent Real Scrapers

This document explains how to use the real property scrapers in Denver4Rent.

## 🚀 Activating Real Scrapers

The real scrapers are now **ACTIVE** by default! You can control which ones to use through the Streamlit interface.

## 📋 Available Scrapers

### 1. **Mock Scraper** (Always Enabled)
- **Purpose**: Testing and development
- **Data**: Generated sample data
- **Speed**: Instant
- **Use Case**: When testing the app or when real scrapers are blocked

### 2. **Craigslist Scraper**
- **Website**: denver.craigslist.org
- **Data**: Real rental listings
- **Features**: Price filtering, bedroom/bathroom filtering
- **Speed**: Medium (with rate limiting)
- **Requirements**: Chrome/Chromium browser

### 3. **Redfin Scraper**
- **Website**: redfin.com
- **Data**: Real rental listings
- **Features**: Property details, photos, maps
- **Speed**: Slow (JavaScript-heavy site)
- **Requirements**: Chrome/Chromium browser

### 4. **Zillow Scraper**
- **Website**: zillow.com
- **Data**: Real rental listings
- **Features**: Comprehensive property information
- **Speed**: Slow (JavaScript-heavy site)
- **Requirements**: Chrome/Chromium browser

## ⚙️ Configuration

### Streamlit Interface
In the sidebar, you'll find a "🤖 Scraper Settings" section where you can:
- ✅ Enable/disable individual scrapers
- ⚠️ See warnings about real scrapers
- 🔍 Control which sources to search

### Configuration File
You can also modify `config.py` to change default settings:

```python
SCRAPER_CONFIG = {
    'enabled_scrapers': ['mock', 'craigslist', 'redfin', 'zillow'],
    'scraper_settings': {
        'craigslist': {
            'enabled': True,
            'max_results': 30,
            'delay_between_requests': 1.0,
            'use_selenium': True
        },
        # ... other scrapers
    }
}
```

## 🛡️ Rate Limiting & Anti-Blocking

The scrapers include several features to avoid being blocked:

- **Random delays** between requests
- **User-Agent rotation** using fake-useragent
- **Selenium fallback** when requests fail
- **Retry logic** with exponential backoff
- **Respectful scraping** with configurable delays

## 🚨 Important Notes

### Legal & Ethical Use
- **Respect robots.txt** files
- **Don't overload** websites with requests
- **Use for personal research** only
- **Comply with website terms of service**

### Performance Considerations
- **Real scrapers are slower** than mock data
- **Selenium requires Chrome/Chromium** to be installed
- **Some websites may block** automated access
- **Results may vary** based on website changes

### Troubleshooting
If a scraper fails:
1. Check if the website is accessible in your browser
2. Verify Chrome/Chromium is installed
3. Try reducing the number of results requested
4. Check the console for error messages

## 🧪 Testing

Run the test script to verify scrapers are working:

```bash
python test_real_scrapers.py
```

This will test each scraper individually and show results.

## 🔧 Advanced Configuration

### Customizing Delays
```python
# In config.py
'rate_limiting': {
    'requests_per_minute': 30,
    'delay_between_sites': 2.0,
    'max_retries': 3,
    'retry_delay': 5.0
}
```

### Selenium Options
```python
# In base_scraper.py
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')
chrome_options.add_argument('--disable-blink-features=AutomationControlled')
```

## 📊 Expected Results

With all scrapers enabled, you should see:
- **Mock**: 20 sample properties
- **Craigslist**: 0-30 real properties
- **Redfin**: 0-25 real properties  
- **Zillow**: 0-25 real properties

**Total**: 20-100 properties (depending on availability and blocking)

## 🎯 Best Practices

1. **Start with mock data** to test the app
2. **Enable real scrapers** one at a time
3. **Use reasonable search criteria** to avoid overwhelming scrapers
4. **Monitor console output** for errors
5. **Respect rate limits** - don't run searches too frequently

## 🆘 Getting Help

If you encounter issues:
1. Check the console for error messages
2. Verify your internet connection
3. Try disabling problematic scrapers
4. Check if websites have changed their structure
5. Consider using only mock data for testing

---

**Happy House Hunting! 🏠🔍**
