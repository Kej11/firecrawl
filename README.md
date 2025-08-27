# Steam Data Scraper Test Suite

A comprehensive testing framework for evaluating Firecrawl's performance on Steam and SteamDB pages.

## Features

- **Multiple Page Type Support**: Tests individual game pages, search results, and SteamDB data
- **Strategy Comparison**: Compare different extraction strategies (markdown, JSON schema, prompt-based)
- **Quality Scoring**: Automated quality assessment of extracted data
- **Detailed Reporting**: Rich console output and JSON export of results

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up your Firecrawl API key:
```bash
export FIRECRAWL_API_KEY=your_api_key_here
```

Or create a `.env` file based on `.env.example`

## Usage

Run the test suite:
```bash
python steam_scraper_test.py
```

### Test Options

1. **Run all tests**: Complete test suite across all page types
2. **Test specific page**: Focus on a single test case
3. **Compare strategies**: Test different extraction methods on the same page
4. **Quick test**: Run first 3 tests only for rapid validation

## Test Coverage

### Page Types Tested

- **Game Detail Pages**: Individual Steam game pages (AAA, F2P, Early Access)
- **List Pages**: Search results, wishlists, top sellers
- **SteamDB Pages**: Player charts, sales data

### Data Extracted

- Game metadata (title, price, developer)
- Reviews and ratings
- System requirements
- Tags and categories
- Player statistics (SteamDB)
- Price history and sales data

## Quality Metrics

Each test evaluates:
- **Field Coverage**: Percentage of expected fields found
- **Data Completeness**: Non-empty values ratio
- **Structure Depth**: Nested data extraction capability
- **Array Population**: Lists with actual items

## Output

Results are saved to `steam_scraper_test_results.json` including:
- Test execution timestamps
- Success/failure status
- Extraction times
- Quality scores
- Missing fields analysis
- Sample extracted data

## Recommendations

Based on testing, recommended approaches:

1. **Individual Games**: Use `/scrape` with JSON schema for structured extraction
2. **Game Lists**: Use `/scrape` with actions for dynamic content loading
3. **Real-time Queries**: Implement caching with `maxAge` parameter
4. **Batch Processing**: Use `/crawl` for comprehensive site coverage

## Next Steps

After running tests:
1. Review quality scores to identify best strategies
2. Implement production scrapers based on test results
3. Set up database storage for extracted data
4. Build agent integration for live queries