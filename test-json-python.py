"""
Testing JSON extraction methods in Python SDK
Based on successful Node.js patterns
"""

import os
import json
from firecrawl import FirecrawlApp
from dotenv import load_dotenv

load_dotenv()

app = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))

# Test schema
game_schema = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "price": {
            "type": "object", 
            "properties": {
                "current": {"type": "string"},
                "original": {"type": "string"},
                "discount": {"type": "string"}
            }
        },
        "developer": {"type": "string"},
        "publisher": {"type": "string"},
        "reviews": {
            "type": "object",
            "properties": {
                "summary": {"type": "string"},
                "percentage": {"type": "string"},
                "count": {"type": "string"}
            }
        },
        "tags": {"type": "array", "items": {"type": "string"}}
    }
}

def test_extract_format():
    """Test the working extract format from Node.js"""
    print("\n🔵 Python Test: Extract format (working in Node.js)")
    
    try:
        # This worked in Node.js, try Python equivalent
        result = app.scrape(
            'https://store.steampowered.com/app/730/CounterStrike_2/',
            formats=['extract'],
            extract_options={
                'prompt': 'Extract game title, price, developer, and reviews from this Steam page',
                'schema': game_schema
            }
        )
        
        print("✅ Success!")
        if hasattr(result, 'extract'):
            print("Extracted:", json.dumps(result.extract, indent=2))
        else:
            print("Response attributes:", dir(result))
            print("Full result:", result)
        return result
    except Exception as e:
        print(f"❌ Failed: {str(e)}")
        return None

def test_extract_parameter():
    """Test extract as a separate parameter"""
    print("\n🔵 Python Test: Extract as parameter")
    
    try:
        result = app.scrape(
            'https://store.steampowered.com/app/730/CounterStrike_2/',
            formats=['extract'],
            extract={
                'prompt': 'Extract game information including title, price, developer, and user reviews',
                'schema': game_schema
            }
        )
        
        print("✅ Success!")
        print("Extracted:", json.dumps(result.extract if hasattr(result, 'extract') else str(result), indent=2))
        return result
    except Exception as e:
        print(f"❌ Failed: {str(e)}")
        return None

def test_json_only():
    """Test JSON format only"""
    print("\n🔵 Python Test: JSON format only")
    
    try:
        result = app.scrape(
            'https://store.steampowered.com/app/730/CounterStrike_2/',
            formats=['json']
        )
        
        print("✅ Success!")
        print("Result:", json.dumps(result.json if hasattr(result, 'json') else str(result), indent=2))
        return result
    except Exception as e:
        print(f"❌ Failed: {str(e)}")
        return None

def test_markdown_parsing():
    """Test reliable markdown approach"""
    print("\n🔵 Python Test: Markdown + Manual Parsing")
    
    try:
        result = app.scrape(
            'https://store.steampowered.com/app/730/CounterStrike_2/',
            formats=['markdown']
        )
        
        markdown = result.markdown
        
        # Extract data manually (similar to Node.js version)
        extracted = {
            "title": extract_title(markdown),
            "price": extract_price(markdown),
            "developer": extract_developer(markdown),
            "reviews": extract_reviews(markdown),
            "tags": extract_tags(markdown)
        }
        
        print("✅ Success!")
        print("Manually extracted:", json.dumps(extracted, indent=2))
        return extracted
    except Exception as e:
        print(f"❌ Failed: {str(e)}")
        return None

def extract_title(markdown):
    """Extract game title from markdown"""
    import re
    
    # Try different patterns
    patterns = [
        r'^#\s+(.+?)$',  # H1 heading
        r'Counter-Strike\s*2',  # Specific game
        r'\*\*Title:\*\*\s*(.+?)$',  # Bold label
        r'title["\']:\s*["\']([^"\']+)["\']'  # JSON-like
    ]
    
    for pattern in patterns:
        match = re.search(pattern, markdown, re.MULTILINE | re.IGNORECASE)
        if match:
            return match.group(1) if match.groups() else match.group(0)
    
    return "Unknown"

def extract_price(markdown):
    """Extract price from markdown"""
    import re
    
    if 'Free To Play' in markdown or 'Free to Play' in markdown:
        return 'Free to Play'
    
    # Look for price patterns
    price_match = re.search(r'\$[\d.]+', markdown)
    return price_match.group(0) if price_match else 'Unknown'

def extract_developer(markdown):
    """Extract developer from markdown"""
    import re
    
    patterns = [
        r'Developer:?\s*\[?([^\]\n]+)',
        r'\*\*Developer:\*\*\s*\[?([^\]\n]+)',
        r'Developer["\']:\s*["\']([^"\']+)["\']'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, markdown, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    
    return "Unknown"

def extract_reviews(markdown):
    """Extract review info from markdown"""
    import re
    
    summary_match = re.search(r'(Very Positive|Mostly Positive|Mixed|Mostly Negative|Very Negative|Overwhelmingly Positive)', markdown)
    percentage_match = re.search(r'(\d+)%\s+of\s+the\s+[\d,]+\s+user\s+reviews', markdown)
    
    return {
        "summary": summary_match.group(1) if summary_match else "Unknown",
        "percentage": percentage_match.group(1) + "%" if percentage_match else "Unknown"
    }

def extract_tags(markdown):
    """Extract game tags from markdown"""
    import re
    
    # Look for tag sections
    tag_patterns = [
        r'Popular user-defined tags[^:]*:\s*([^\n]+)',
        r'Tags:?\s*([^\n]+)',
        r'\[([^\]]+)\](?:\([^)]+\))?\s*\[([^\]]+)\]'  # Multiple bracketed tags
    ]
    
    for pattern in tag_patterns:
        match = re.search(pattern, markdown, re.IGNORECASE)
        if match:
            tags_text = match.group(1)
            # Split and clean tags
            tags = re.split(r'[\[\],]', tags_text)
            cleaned_tags = []
            for tag in tags[:5]:  # Limit to 5 tags
                tag = tag.strip()
                if tag and not any(char in tag for char in ['(', ')', '?', 'snr=']):
                    cleaned_tags.append(tag)
            return cleaned_tags
    
    return []

def test_extract_api():
    """Test the dedicated extract API"""
    print("\n🔵 Python Test: Extract API Endpoint")
    
    try:
        result = app.extract(
            urls=['https://store.steampowered.com/app/730/CounterStrike_2/'],
            schema=game_schema,
            prompt='Extract game information from this Steam page'
        )
        
        print("✅ Success!")
        if hasattr(result, 'data'):
            data = result.data[0] if isinstance(result.data, list) else result.data
            print("Extracted:", json.dumps(data, indent=2))
        else:
            print("Result:", str(result))
        return result
    except Exception as e:
        print(f"❌ Failed: {str(e)}")
        return None

def run_python_tests():
    """Run all Python JSON extraction tests"""
    print("🐍 Python JSON Extraction Tests")
    print("Testing various approaches to get structured data from Steam pages\n")
    
    results = []
    
    # Test all methods
    results.append(("Extract Format", test_extract_format()))
    results.append(("Extract Parameter", test_extract_parameter()))
    results.append(("JSON Only", test_json_only()))
    results.append(("Markdown Parsing", test_markdown_parsing()))
    results.append(("Extract API", test_extract_api()))
    
    # Summary
    print("\n" + "="*60)
    print("📊 Python Test Results\n")
    
    successful = sum(1 for name, result in results if result is not None)
    
    print(f"✅ Successful: {successful}/{len(results)}")
    
    print("\n🎯 Working Approaches:")
    for name, result in results:
        if result is not None:
            print(f"  ✓ {name}")
        else:
            print(f"  ✗ {name}")
    
    print("\n📝 Final Recommendations:")
    print("1. Use Extract API endpoint for structured data")
    print("2. Use markdown + manual parsing for reliability")
    print("3. Scrape 'extract' format doesn't work in Python SDK")
    print("4. JSON-only format needs proper parameters")

if __name__ == "__main__":
    run_python_tests()