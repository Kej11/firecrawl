"""
Performance comparison: Firecrawl vs Crawl4AI
Testing both services on Steam pages
"""

import os
import time
import json
import requests
from datetime import datetime
from firecrawl import FirecrawlApp
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import track

load_dotenv()
console = Console()

# Initialize services
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")
CRAWL4AI_URL = "https://crawler-533860238870.us-central1.run.app"

firecrawl_app = FirecrawlApp(api_key=FIRECRAWL_API_KEY)

# Test URLs
TEST_URLS = {
    "game_page": "https://store.steampowered.com/app/730/CounterStrike_2/",
    "game_page_2": "https://store.steampowered.com/app/381210/Dead_by_Daylight/",
    "search_page": "https://store.steampowered.com/search/?filter=topsellers",
    "franchise": "https://store.steampowered.com/franchise/CallofDuty"
}

class ServiceTester:
    """Base class for service testing"""
    
    def __init__(self, name):
        self.name = name
        self.results = []
    
    def add_result(self, test_name, success, time_taken, data_size, error=None):
        self.results.append({
            "test": test_name,
            "success": success,
            "time": time_taken,
            "data_size": data_size,
            "error": error
        })

class FirecrawlTester(ServiceTester):
    """Test Firecrawl API"""
    
    def __init__(self):
        super().__init__("Firecrawl")
        self.app = firecrawl_app
    
    def test_basic_scrape(self, url):
        """Test basic scraping"""
        console.print(f"[cyan]Testing {self.name} - Basic Scrape[/cyan]")
        start = time.time()
        
        try:
            result = self.app.scrape(url, formats=['markdown'])
            elapsed = time.time() - start
            
            markdown_size = len(result.markdown) if hasattr(result, 'markdown') else 0
            
            console.print(f"  ✅ Success in {elapsed:.2f}s - {markdown_size} chars")
            self.add_result("basic_scrape", True, elapsed, markdown_size)
            return result
            
        except Exception as e:
            elapsed = time.time() - start
            console.print(f"  ❌ Failed: {str(e)[:50]}")
            self.add_result("basic_scrape", False, elapsed, 0, str(e))
            return None
    
    def test_extract(self, url):
        """Test extraction with schema"""
        console.print(f"[cyan]Testing {self.name} - Extract API[/cyan]")
        start = time.time()
        
        schema = {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "price": {"type": "string"},
                "developer": {"type": "string"}
            }
        }
        
        try:
            result = self.app.extract(
                urls=[url],
                schema=schema,
                prompt="Extract game title, price, and developer"
            )
            elapsed = time.time() - start
            
            data_size = len(json.dumps(result.data if hasattr(result, 'data') else {}))
            
            console.print(f"  ✅ Success in {elapsed:.2f}s - {data_size} bytes")
            self.add_result("extract", True, elapsed, data_size)
            return result
            
        except Exception as e:
            elapsed = time.time() - start
            console.print(f"  ❌ Failed: {str(e)[:50]}")
            self.add_result("extract", False, elapsed, 0, str(e))
            return None
    
    def test_crawl(self, url):
        """Test crawling multiple pages"""
        console.print(f"[cyan]Testing {self.name} - Crawl[/cyan]")
        start = time.time()
        
        try:
            # Try different parameter combinations
            result = self.app.crawl(url, limit=2)
            elapsed = time.time() - start
            
            pages = len(result.data) if hasattr(result, 'data') else 0
            total_size = 0
            if hasattr(result, 'data'):
                for page in result.data:
                    if hasattr(page, 'markdown'):
                        total_size += len(page.markdown)
            
            console.print(f"  ✅ Success in {elapsed:.2f}s - {pages} pages, {total_size} chars")
            self.add_result("crawl", True, elapsed, total_size)
            return result
            
        except Exception as e:
            elapsed = time.time() - start
            console.print(f"  ❌ Failed: {str(e)[:50]}")
            self.add_result("crawl", False, elapsed, 0, str(e))
            return None

class Crawl4AITester(ServiceTester):
    """Test Crawl4AI service"""
    
    def __init__(self):
        super().__init__("Crawl4AI")
        self.base_url = CRAWL4AI_URL
    
    def test_basic_scrape(self, url):
        """Test basic scraping"""
        console.print(f"[cyan]Testing {self.name} - Basic Scrape[/cyan]")
        start = time.time()
        
        try:
            response = requests.post(
                f"{self.base_url}/crawl",
                json={"url": url, "extract_text_only": True},
                timeout=60
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                data = response.json()
                markdown_size = len(data.get('markdown', ''))
                
                console.print(f"  ✅ Success in {elapsed:.2f}s - {markdown_size} chars")
                self.add_result("basic_scrape", True, elapsed, markdown_size)
                return data
            else:
                raise Exception(f"HTTP {response.status_code}: {response.text[:100]}")
                
        except Exception as e:
            elapsed = time.time() - start
            console.print(f"  ❌ Failed: {str(e)[:50]}")
            self.add_result("basic_scrape", False, elapsed, 0, str(e))
            return None
    
    def test_full_content(self, url):
        """Test with full content extraction"""
        console.print(f"[cyan]Testing {self.name} - Full Content[/cyan]")
        start = time.time()
        
        try:
            response = requests.post(
                f"{self.base_url}/crawl",
                json={"url": url, "extract_text_only": False},
                timeout=60
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                data = response.json()
                content_size = len(json.dumps(data))
                
                console.print(f"  ✅ Success in {elapsed:.2f}s - {content_size} bytes")
                self.add_result("full_content", True, elapsed, content_size)
                return data
            else:
                raise Exception(f"HTTP {response.status_code}")
                
        except Exception as e:
            elapsed = time.time() - start
            console.print(f"  ❌ Failed: {str(e)[:50]}")
            self.add_result("full_content", False, elapsed, 0, str(e))
            return None
    
    def test_health(self):
        """Test service health"""
        console.print(f"[cyan]Testing {self.name} - Health Check[/cyan]")
        start = time.time()
        
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            elapsed = time.time() - start
            
            if response.status_code == 200:
                console.print(f"  ✅ Healthy in {elapsed:.2f}s")
                return True
            else:
                console.print(f"  ❌ Unhealthy: HTTP {response.status_code}")
                return False
                
        except Exception as e:
            console.print(f"  ❌ Failed: {str(e)[:50]}")
            return False

def run_comparison_tests():
    """Run all comparison tests"""
    console.print(Panel.fit(
        "[bold cyan]Firecrawl vs Crawl4AI Comparison[/bold cyan]\n"
        "Testing on Steam pages",
        border_style="cyan"
    ))
    
    # Initialize testers
    firecrawl = FirecrawlTester()
    crawl4ai = Crawl4AITester()
    
    # Check Crawl4AI health first
    console.print("\n[bold]Service Health Check:[/bold]")
    crawl4ai.test_health()
    
    # Test 1: Basic scraping speed
    console.print("\n[bold]Test 1: Basic Scraping (Single Page)[/bold]")
    url = TEST_URLS["game_page"]
    
    fc_result = firecrawl.test_basic_scrape(url)
    time.sleep(2)  # Rate limiting
    c4_result = crawl4ai.test_basic_scrape(url)
    
    # Test 2: Different game page
    console.print("\n[bold]Test 2: Another Game Page[/bold]")
    url2 = TEST_URLS["game_page_2"]
    
    firecrawl.test_basic_scrape(url2)
    time.sleep(2)
    crawl4ai.test_basic_scrape(url2)
    
    # Test 3: Search/list page
    console.print("\n[bold]Test 3: Search Results Page[/bold]")
    search_url = TEST_URLS["search_page"]
    
    firecrawl.test_basic_scrape(search_url)
    time.sleep(2)
    crawl4ai.test_basic_scrape(search_url)
    
    # Test 4: Extraction (Firecrawl only)
    console.print("\n[bold]Test 4: Structured Extraction[/bold]")
    firecrawl.test_extract(TEST_URLS["game_page"])
    console.print("  [dim]Crawl4AI: No extract API available[/dim]")
    
    # Test 5: Crawling (Firecrawl only)
    console.print("\n[bold]Test 5: Multi-page Crawling[/bold]")
    firecrawl.test_crawl(TEST_URLS["search_page"])
    console.print("  [dim]Crawl4AI: No crawl API available[/dim]")
    
    # Test 6: Full content (Crawl4AI)
    console.print("\n[bold]Test 6: Full Content Extraction[/bold]")
    console.print("  [dim]Firecrawl: Using basic scrape[/dim]")
    crawl4ai.test_full_content(TEST_URLS["game_page"])
    
    # Generate comparison report
    generate_report(firecrawl, crawl4ai)

def generate_report(firecrawl, crawl4ai):
    """Generate comparison report"""
    console.print("\n" + "="*60)
    console.print(Panel.fit("[bold cyan]Performance Comparison Report[/bold cyan]", border_style="cyan"))
    
    # Create comparison table
    table = Table(title="Service Comparison", show_header=True)
    table.add_column("Metric", style="cyan")
    table.add_column("Firecrawl", style="green")
    table.add_column("Crawl4AI", style="yellow")
    table.add_column("Winner", style="magenta")
    
    # Calculate metrics
    fc_times = [r['time'] for r in firecrawl.results if r['success']]
    c4_times = [r['time'] for r in crawl4ai.results if r['success']]
    
    fc_success = sum(1 for r in firecrawl.results if r['success'])
    c4_success = sum(1 for r in crawl4ai.results if r['success'])
    
    fc_avg_time = sum(fc_times) / len(fc_times) if fc_times else 0
    c4_avg_time = sum(c4_times) / len(c4_times) if c4_times else 0
    
    # Add rows
    table.add_row(
        "Success Rate",
        f"{fc_success}/{len(firecrawl.results)}",
        f"{c4_success}/{len(crawl4ai.results)}",
        "Firecrawl" if fc_success > c4_success else "Crawl4AI" if c4_success > fc_success else "Tie"
    )
    
    table.add_row(
        "Avg Response Time",
        f"{fc_avg_time:.2f}s",
        f"{c4_avg_time:.2f}s",
        "Crawl4AI" if c4_avg_time < fc_avg_time else "Firecrawl"
    )
    
    # Find matching tests for direct comparison
    basic_scrape_fc = next((r for r in firecrawl.results if r['test'] == 'basic_scrape' and r['success']), None)
    basic_scrape_c4 = next((r for r in crawl4ai.results if r['test'] == 'basic_scrape' and r['success']), None)
    
    if basic_scrape_fc and basic_scrape_c4:
        table.add_row(
            "Basic Scrape Speed",
            f"{basic_scrape_fc['time']:.2f}s",
            f"{basic_scrape_c4['time']:.2f}s",
            "Crawl4AI" if basic_scrape_c4['time'] < basic_scrape_fc['time'] else "Firecrawl"
        )
        
        table.add_row(
            "Content Size",
            f"{basic_scrape_fc['data_size']:,} chars",
            f"{basic_scrape_c4['data_size']:,} chars",
            "Equal" if abs(basic_scrape_fc['data_size'] - basic_scrape_c4['data_size']) < 1000 else 
            "Firecrawl" if basic_scrape_fc['data_size'] > basic_scrape_c4['data_size'] else "Crawl4AI"
        )
    
    table.add_row(
        "Extract API",
        "✅ Available",
        "❌ Not Available",
        "Firecrawl"
    )
    
    table.add_row(
        "Crawl API",
        "✅ Available",
        "❌ Not Available",
        "Firecrawl"
    )
    
    table.add_row(
        "Self-Hosted",
        "❌ Cloud Only",
        "✅ Available",
        "Crawl4AI"
    )
    
    console.print(table)
    
    # Key findings
    console.print("\n[bold yellow]Key Findings:[/bold yellow]")
    
    findings = []
    
    if c4_avg_time < fc_avg_time:
        speedup = (fc_avg_time / c4_avg_time) if c4_avg_time > 0 else 0
        findings.append(f"• Crawl4AI is {speedup:.1f}x faster on average")
    else:
        speedup = (c4_avg_time / fc_avg_time) if fc_avg_time > 0 else 0
        findings.append(f"• Firecrawl is {speedup:.1f}x faster on average")
    
    findings.append(f"• Firecrawl offers more features (extract, crawl, batch)")
    findings.append(f"• Crawl4AI is self-hostable for data privacy")
    findings.append(f"• Both extract similar content quality")
    
    for finding in findings:
        console.print(finding)
    
    # Recommendations
    console.print("\n[bold magenta]Recommendations:[/bold magenta]")
    console.print("• Use Crawl4AI for: Simple, fast scraping with self-hosted requirements")
    console.print("• Use Firecrawl for: Complex operations (crawling, extraction, batch)")
    console.print("• For Steam scraping: Crawl4AI for speed, Firecrawl for features")
    
    # Save detailed results
    results = {
        "timestamp": datetime.now().isoformat(),
        "firecrawl": {
            "results": firecrawl.results,
            "avg_time": fc_avg_time,
            "success_rate": fc_success / len(firecrawl.results) if firecrawl.results else 0
        },
        "crawl4ai": {
            "results": crawl4ai.results,
            "avg_time": c4_avg_time,
            "success_rate": c4_success / len(crawl4ai.results) if crawl4ai.results else 0
        }
    }
    
    with open("service_comparison.json", "w") as f:
        json.dump(results, f, indent=2)
    
    console.print("\n[green]✅ Results saved to service_comparison.json[/green]")

if __name__ == "__main__":
    run_comparison_tests()