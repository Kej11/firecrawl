import os
from firecrawl import Firecrawl
from dotenv import load_dotenv

load_dotenv()

app = Firecrawl(api_key=os.getenv('FIRECRAWL_API_KEY'))

print("🔍 Testing Python SDK object structure")

# Test basic scrape
try:
    result = app.scrape('https://store.steampowered.com/app/730/CounterStrike_2/', formats=[{
        'type': 'json',
        'prompt': 'Extract game title and price'
    }])
    
    print("✅ Basic scrape successful")
    print(f"Result type: {type(result)}")
    print(f"Result attributes: {dir(result)}")
    
    if hasattr(result, 'json'):
        print(f"JSON data: {result.json}")
    if hasattr(result, 'data'):
        print(f"Data: {result.data}")
    if hasattr(result, '__dict__'):
        print(f"Dict: {result.__dict__}")
        
except Exception as e:
    print(f"❌ Basic scrape failed: {e}")

# Test extract
try:
    result = app.extract(urls=['https://store.steampowered.com/app/730/CounterStrike_2/'], prompt="Extract game title")
    
    print(f"\n✅ Extract successful")
    print(f"Extract result type: {type(result)}")
    print(f"Extract attributes: {dir(result)}")
    
    if hasattr(result, 'data'):
        print(f"Extract data: {result.data}")
    if hasattr(result, '__dict__'):
        print(f"Extract dict: {result.__dict__}")
        
except Exception as e:
    print(f"❌ Extract failed: {e}")