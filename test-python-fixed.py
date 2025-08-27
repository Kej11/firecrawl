"""
Fixed Python tests for Firecrawl v3 API
Matching the Node.js test suite for comparison
"""

import os
import time
import json
from datetime import datetime
from firecrawl import FirecrawlApp
from dotenv import load_dotenv

load_dotenv()

app = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))

# Test data
game_schema = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "price": {"type": "string"},
        "developer": {"type": "string"},
        "publisher": {"type": "string"},
        "reviews": {"type": "string"},
        "tags": {"type": "array", "items": {"type": "string"}}
    }
}

def test_basic_scrape():
    """Test basic scraping with markdown and HTML"""
    print("\n🔵 Testing Basic Scrape (Markdown + HTML)...")
    start = time.time()
    try:
        result = app.scrape(
            'https://store.steampowered.com/app/730/CounterStrike_2/',
            formats=['markdown', 'html', 'links']
        )
        elapsed = time.time() - start
        
        # Access attributes of the Document object
        markdown_len = len(result.markdown) if hasattr(result, 'markdown') and result.markdown else 0
        html_len = len(result.html) if hasattr(result, 'html') and result.html else 0
        links_count = len(result.links) if hasattr(result, 'links') and result.links else 0
        
        print(f"✅ Success in {elapsed:.3f}s")
        print(f"  • Markdown: {markdown_len} chars")
        print(f"  • HTML: {html_len} chars")
        print(f"  • Links: {links_count} found")
        return {"success": True, "time": elapsed}
    except Exception as e:
        print(f"❌ Failed: {str(e)}")
        return {"success": False, "error": str(e)}

def test_json_extraction():
    """Test JSON extraction with schema"""
    print("\n🔵 Testing JSON Extraction (with schema)...")
    start = time.time()
    try:
        # Try the v3 format
        result = app.scrape(
            'https://store.steampowered.com/app/730/CounterStrike_2/',
            formats=['json'],
            json_schema=game_schema  # Try json_schema instead of jsonSchema
        )
        elapsed = time.time() - start
        
        # Access the JSON data
        json_data = result.json if hasattr(result, 'json') else None
        
        print(f"✅ Success in {elapsed:.3f}s")
        if json_data:
            print(f"  Extracted data: {json.dumps(json_data, indent=2)}")
        return {"success": True, "time": elapsed}
    except Exception as e:
        print(f"❌ Failed: {str(e)}")
        # Try alternative approach
        try:
            print("  Trying alternative format...")
            result = app.scrape(
                'https://store.steampowered.com/app/730/CounterStrike_2/',
                formats=['markdown']  # Just get markdown and parse it ourselves
            )
            print("  ✅ Got markdown, would need custom parsing")
        except:
            pass
        return {"success": False, "error": str(e)}

def test_extract():
    """Test extract endpoint"""
    print("\n🔵 Testing Extract Endpoint...")
    start = time.time()
    try:
        result = app.extract(
            urls=['https://store.steampowered.com/app/381210/Dead_by_Daylight/'],
            schema=game_schema,
            prompt='Extract the game title, current price, developer name, and user review summary'
        )
        elapsed = time.time() - start
        
        print(f"✅ Success in {elapsed:.3f}s")
        if hasattr(result, 'data') and result.data:
            print(f"  Extracted: {json.dumps(result.data[0] if isinstance(result.data, list) else result.data, indent=2)}")
        return {"success": True, "time": elapsed}
    except Exception as e:
        print(f"❌ Failed: {str(e)}")
        return {"success": False, "error": str(e)}

def test_crawl():
    """Test crawling"""
    print("\n🔵 Testing Crawl (multiple pages)...")
    start = time.time()
    try:
        # Use async=False for synchronous crawl
        result = app.crawl(
            'https://store.steampowered.com/search/?filter=topsellers',
            limit=3,
            async_mode=False  # Changed from wait_until_done
        )
        elapsed = time.time() - start
        
        pages_count = 0
        total_content = 0
        
        if hasattr(result, 'data') and result.data:
            pages_count = len(result.data)
            for page in result.data:
                if hasattr(page, 'markdown') and page.markdown:
                    total_content += len(page.markdown)
        
        print(f"✅ Success in {elapsed:.3f}s")
        print(f"  • Pages crawled: {pages_count}")
        print(f"  • Total content: {total_content} chars")
        return {"success": True, "time": elapsed, "pages": pages_count}
    except Exception as e:
        print(f"❌ Failed: {str(e)}")
        return {"success": False, "error": str(e)}

def test_batch_scrape():
    """Test batch scraping"""
    print("\n🔵 Testing Batch Scrape...")
    urls = [
        'https://store.steampowered.com/app/730/CounterStrike_2/',
        'https://store.steampowered.com/app/570/Dota_2/',
        'https://store.steampowered.com/app/440/Team_Fortress_2/'
    ]
    start = time.time()
    try:
        # Start batch job
        job = app.batch_scrape(urls, formats=['markdown'])
        
        # Poll for completion
        max_wait = 60
        poll_interval = 5
        elapsed_wait = 0
        
        while elapsed_wait < max_wait:
            status = app.get_batch_scrape_status(job.id if hasattr(job, 'id') else job['id'])
            
            if hasattr(status, 'status'):
                if status.status == 'completed':
                    elapsed = time.time() - start
                    pages_count = len(status.data) if hasattr(status, 'data') else 0
                    print(f"✅ Success in {elapsed:.3f}s")
                    print(f"  • URLs processed: {pages_count}/{len(urls)}")
                    return {"success": True, "time": elapsed}
                elif status.status == 'failed':
                    raise Exception("Batch job failed")
            
            time.sleep(poll_interval)
            elapsed_wait += poll_interval
        
        raise Exception("Batch job timed out")
        
    except Exception as e:
        print(f"❌ Failed: {str(e)}")
        return {"success": False, "error": str(e)}

def run_all_tests():
    """Run all tests and compare with Node.js results"""
    print("🚀 Firecrawl Python SDK - Fixed Test Suite\n")
    print("Testing all features with Steam pages...\n")
    
    results = []
    
    # Run tests
    results.append(("Basic Scrape", test_basic_scrape()))
    results.append(("JSON Extract", test_json_extraction()))
    results.append(("Extract API", test_extract()))
    results.append(("Crawl", test_crawl()))
    results.append(("Batch", test_batch_scrape()))
    
    # Summary
    print("\n" + "="*60)
    print("📊 Python Test Summary\n")
    
    successful = sum(1 for _, r in results if r.get("success"))
    total_time = sum(r.get("time", 0) for _, r in results)
    
    print(f"✅ Successful: {successful}/{len(results)}")
    print(f"⏱️  Total time: {total_time:.2f}s")
    print(f"⚡ Average time: {total_time / len(results):.2f}s")
    
    # Save results for comparison
    with open("python_results.json", "w") as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "results": results,
            "summary": {
                "successful": successful,
                "total": len(results),
                "total_time": total_time,
                "avg_time": total_time / len(results)
            }
        }, f, indent=2, default=str)
    
    print("\n✨ Python SDK testing complete!")
    print("Results saved to python_results.json")

if __name__ == "__main__":
    run_all_tests()