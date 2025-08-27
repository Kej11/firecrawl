"""
Test runner for Firecrawl v3 API
Fixed to use correct v3 method names and parameters
"""

import os
import sys
import asyncio
import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import track

console = Console()

@dataclass
class TestResult:
    name: str
    test_type: str
    success: bool
    execution_time: float
    data_size: int = 0
    error: Optional[str] = None
    extracted_fields: List[str] = field(default_factory=list)
    quality_score: float = 0.0

class FirecrawlV3Tester:
    """Test suite for Firecrawl v3 API"""
    
    def __init__(self, api_key: str):
        from firecrawl import FirecrawlApp
        self.app = FirecrawlApp(api_key=api_key)
        self.results: List[TestResult] = []
        
        # Game schema for structured extraction
        self.game_schema = {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "appId": {"type": "string"},
                "price": {
                    "type": "object",
                    "properties": {
                        "current": {"type": "string"},
                        "original": {"type": "string"},
                        "discount": {"type": "string"}
                    }
                },
                "reviews": {
                    "type": "object", 
                    "properties": {
                        "summary": {"type": "string"},
                        "count": {"type": "string"}
                    }
                },
                "developer": {"type": "string"},
                "publisher": {"type": "string"},
                "tags": {"type": "array", "items": {"type": "string"}},
                "description": {"type": "string"}
            }
        }
    
    def test_basic_scrape(self, url: str) -> TestResult:
        """Test basic scraping with v3 API"""
        console.print(f"\n[cyan]Testing Basic Scrape:[/cyan] {url}")
        start_time = time.time()
        
        try:
            # Use v3 scrape method
            result = self.app.scrape(
                url,
                formats=["markdown", "links", "html"]
            )
            
            execution_time = time.time() - start_time
            
            # Check what we got
            extracted_fields = []
            if "markdown" in result and result["markdown"]:
                extracted_fields.append("markdown")
            if "links" in result and result["links"]:
                extracted_fields.append("links")
            if "html" in result and result["html"]:
                extracted_fields.append("html")
            
            data_size = len(json.dumps(result))
            quality_score = len(extracted_fields) / 3  # Expected 3 formats
            
            console.print(f"[green]✓ Success[/green] - {execution_time:.2f}s - {len(extracted_fields)} formats extracted")
            
            return TestResult(
                name="Basic Scrape",
                test_type="scrape",
                success=True,
                execution_time=execution_time,
                data_size=data_size,
                extracted_fields=extracted_fields,
                quality_score=quality_score
            )
            
        except Exception as e:
            console.print(f"[red]✗ Failed:[/red] {str(e)}")
            return TestResult(
                name="Basic Scrape",
                test_type="scrape",
                success=False,
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    def test_json_extraction(self, url: str) -> TestResult:
        """Test JSON extraction with schema"""
        console.print(f"\n[cyan]Testing JSON Extraction:[/cyan] {url}")
        start_time = time.time()
        
        try:
            # Use v3 scrape with JSON format
            result = self.app.scrape(
                url,
                formats=[
                    "markdown",
                    {
                        "type": "json",
                        "schema": self.game_schema
                    }
                ]
            )
            
            execution_time = time.time() - start_time
            
            # Check extracted data
            extracted_fields = []
            json_data = result.get("json", {})
            
            if json_data:
                extracted_fields = list(json_data.keys())
                quality_score = len(extracted_fields) / len(self.game_schema["properties"])
            else:
                quality_score = 0.0
            
            console.print(f"[green]✓ Success[/green] - {execution_time:.2f}s - {len(extracted_fields)} fields extracted")
            if extracted_fields:
                console.print(f"  Fields: {', '.join(extracted_fields[:5])}{' ...' if len(extracted_fields) > 5 else ''}")
            
            return TestResult(
                name="JSON Extraction",
                test_type="json_extract",
                success=True,
                execution_time=execution_time,
                data_size=len(json.dumps(result)),
                extracted_fields=extracted_fields,
                quality_score=quality_score
            )
            
        except Exception as e:
            console.print(f"[red]✗ Failed:[/red] {str(e)}")
            return TestResult(
                name="JSON Extraction",
                test_type="json_extract",
                success=False,
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    def test_smart_crawl(self, url: str) -> TestResult:
        """Test smart crawling with natural language"""
        console.print(f"\n[cyan]Testing Smart Crawl:[/cyan] {url}")
        start_time = time.time()
        
        try:
            # Start crawl with v3 API
            crawl_result = self.app.crawl(
                url,
                limit=5,  # Limit for testing
                formats=["markdown"],
                wait_until_done=True,  # Wait for completion
                timeout=60000  # 60 second timeout
            )
            
            execution_time = time.time() - start_time
            
            # Check results
            if isinstance(crawl_result, dict) and "data" in crawl_result:
                pages_crawled = len(crawl_result["data"])
                data_size = len(json.dumps(crawl_result))
                quality_score = min(pages_crawled / 5, 1.0)  # Expected up to 5 pages
                
                console.print(f"[green]✓ Success[/green] - {execution_time:.2f}s - {pages_crawled} pages crawled")
                
                return TestResult(
                    name="Smart Crawl",
                    test_type="crawl",
                    success=True,
                    execution_time=execution_time,
                    data_size=data_size,
                    extracted_fields=[f"page_{i+1}" for i in range(pages_crawled)],
                    quality_score=quality_score
                )
            else:
                raise Exception("Unexpected crawl result format")
                
        except Exception as e:
            console.print(f"[red]✗ Failed:[/red] {str(e)}")
            return TestResult(
                name="Smart Crawl",
                test_type="crawl",
                success=False,
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    def test_extract(self, url: str) -> TestResult:
        """Test extract endpoint"""
        console.print(f"\n[cyan]Testing Extract:[/cyan] {url}")
        start_time = time.time()
        
        try:
            # Use v3 extract method - note urls should be a list
            result = self.app.extract(
                urls=[url],  # Must be a list
                schema=self.game_schema,
                prompt="Extract detailed game information including title, price, reviews, and tags"
            )
            
            execution_time = time.time() - start_time
            
            # Check extracted data
            extracted_fields = []
            if "data" in result:
                if isinstance(result["data"], list) and result["data"]:
                    extracted_fields = list(result["data"][0].keys()) if isinstance(result["data"][0], dict) else []
                elif isinstance(result["data"], dict):
                    extracted_fields = list(result["data"].keys())
            
            quality_score = len(extracted_fields) / len(self.game_schema["properties"]) if extracted_fields else 0
            
            console.print(f"[green]✓ Success[/green] - {execution_time:.2f}s - {len(extracted_fields)} fields extracted")
            
            return TestResult(
                name="Extract",
                test_type="extract",
                success=True,
                execution_time=execution_time,
                data_size=len(json.dumps(result)),
                extracted_fields=extracted_fields,
                quality_score=quality_score
            )
            
        except Exception as e:
            console.print(f"[red]✗ Failed:[/red] {str(e)}")
            return TestResult(
                name="Extract",
                test_type="extract",
                success=False,
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    def test_batch_scrape(self, urls: List[str]) -> TestResult:
        """Test batch scraping"""
        console.print(f"\n[cyan]Testing Batch Scrape:[/cyan] {len(urls)} URLs")
        start_time = time.time()
        
        try:
            # Use v3 batch_scrape method
            result = self.app.batch_scrape(
                urls,
                formats=["markdown"],
                wait_until_done=True,
                timeout=60000
            )
            
            execution_time = time.time() - start_time
            
            # Check results
            if isinstance(result, dict) and "data" in result:
                successful_scrapes = sum(1 for item in result["data"] if item.get("markdown"))
                quality_score = successful_scrapes / len(urls)
                
                console.print(f"[green]✓ Success[/green] - {execution_time:.2f}s - {successful_scrapes}/{len(urls)} pages scraped")
                
                return TestResult(
                    name="Batch Scrape",
                    test_type="batch",
                    success=True,
                    execution_time=execution_time,
                    data_size=len(json.dumps(result)),
                    extracted_fields=[f"url_{i+1}" for i in range(successful_scrapes)],
                    quality_score=quality_score
                )
            else:
                raise Exception("Unexpected batch result format")
                
        except Exception as e:
            console.print(f"[red]✗ Failed:[/red] {str(e)}")
            return TestResult(
                name="Batch Scrape",
                test_type="batch",
                success=False,
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    def test_search(self, query: str) -> TestResult:
        """Test search functionality"""
        console.print(f"\n[cyan]Testing Search:[/cyan] {query}")
        start_time = time.time()
        
        try:
            # Use v3 search method
            result = self.app.search(
                query=query,
                limit=5
            )
            
            execution_time = time.time() - start_time
            
            # Check results
            if isinstance(result, dict) and "data" in result:
                num_results = len(result["data"])
                quality_score = min(num_results / 5, 1.0)
                
                console.print(f"[green]✓ Success[/green] - {execution_time:.2f}s - {num_results} results found")
                
                return TestResult(
                    name="Search",
                    test_type="search",
                    success=True,
                    execution_time=execution_time,
                    data_size=len(json.dumps(result)),
                    extracted_fields=[f"result_{i+1}" for i in range(num_results)],
                    quality_score=quality_score
                )
            else:
                raise Exception("Unexpected search result format")
                
        except Exception as e:
            console.print(f"[red]✗ Failed:[/red] {str(e)}")
            return TestResult(
                name="Search",
                test_type="search",
                success=False,
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    def run_all_tests(self):
        """Run all tests"""
        console.print(Panel.fit(
            "[bold cyan]Firecrawl V3 API Test Suite[/bold cyan]\n"
            "Testing all major features with Steam pages",
            border_style="cyan"
        ))
        
        # Test URLs
        game_url = "https://store.steampowered.com/app/730/CounterStrike_2/"
        list_url = "https://store.steampowered.com/search/?filter=topsellers"
        
        # Run tests
        self.results.append(self.test_basic_scrape(game_url))
        time.sleep(2)  # Rate limiting
        
        self.results.append(self.test_json_extraction(game_url))
        time.sleep(2)
        
        self.results.append(self.test_extract(game_url))
        time.sleep(2)
        
        # Batch test with multiple URLs
        batch_urls = [
            "https://store.steampowered.com/app/730/CounterStrike_2/",
            "https://store.steampowered.com/app/570/Dota_2/",
            "https://store.steampowered.com/app/440/Team_Fortress_2/"
        ]
        self.results.append(self.test_batch_scrape(batch_urls))
        time.sleep(2)
        
        # Search test
        self.results.append(self.test_search("Steam best multiplayer games 2024"))
        time.sleep(2)
        
        # Crawl test (last because it can take longer)
        self.results.append(self.test_smart_crawl(list_url))
    
    def generate_report(self):
        """Generate test report"""
        console.print("\n" + "="*80)
        console.print(Panel.fit("[bold cyan]Test Results Summary[/bold cyan]", border_style="cyan"))
        
        # Summary statistics
        total_tests = len(self.results)
        successful = sum(1 for r in self.results if r.success)
        failed = total_tests - successful
        avg_time = sum(r.execution_time for r in self.results) / total_tests if total_tests > 0 else 0
        avg_quality = sum(r.quality_score for r in self.results) / total_tests if total_tests > 0 else 0
        
        # Summary table
        summary_table = Table(title="Overall Summary", show_header=True)
        summary_table.add_column("Metric", style="cyan")
        summary_table.add_column("Value", style="yellow")
        
        summary_table.add_row("Total Tests", str(total_tests))
        summary_table.add_row("Successful", f"{successful} ({successful/total_tests:.1%})")
        summary_table.add_row("Failed", f"{failed} ({failed/total_tests:.1%})")
        summary_table.add_row("Average Time", f"{avg_time:.2f}s")
        summary_table.add_row("Average Quality", f"{avg_quality:.1%}")
        
        console.print(summary_table)
        
        # Detailed results
        details_table = Table(title="Detailed Test Results", show_header=True)
        details_table.add_column("Test", style="cyan")
        details_table.add_column("Type", style="blue")
        details_table.add_column("Status", justify="center")
        details_table.add_column("Time (s)", justify="center", style="yellow")
        details_table.add_column("Quality", justify="center", style="magenta")
        details_table.add_column("Data Size", justify="center")
        details_table.add_column("Notes", style="dim")
        
        for result in self.results:
            status = "[green]✓[/green]" if result.success else "[red]✗[/red]"
            notes = result.error[:30] + "..." if result.error and len(result.error) > 30 else result.error if result.error else f"{len(result.extracted_fields)} fields"
            
            details_table.add_row(
                result.name,
                result.test_type,
                status,
                f"{result.execution_time:.2f}",
                f"{result.quality_score:.1%}",
                f"{result.data_size / 1024:.1f}KB" if result.data_size > 0 else "0",
                notes
            )
        
        console.print(details_table)
        
        # Feature analysis
        console.print("\n[bold yellow]Feature Analysis:[/bold yellow]")
        
        test_types = set(r.test_type for r in self.results if r.success)
        console.print(f"Successfully tested features: {', '.join(test_types)}")
        
        if "crawl" in test_types:
            console.print("• [green]Crawling works[/green] - Can navigate multi-page sites")
        if "extract" in test_types:
            console.print("• [green]Extract works[/green] - Structured data extraction available")
        if "batch" in test_types:
            console.print("• [green]Batch processing works[/green] - Efficient multi-URL scraping")
        if "search" in test_types:
            console.print("• [green]Search works[/green] - Web search integration available")
        
        # Save results
        self.save_results()
    
    def save_results(self):
        """Save test results to JSON"""
        results_data = {
            "timestamp": datetime.now().isoformat(),
            "api_version": "v3",
            "summary": {
                "total_tests": len(self.results),
                "successful": sum(1 for r in self.results if r.success),
                "failed": sum(1 for r in self.results if not r.success),
                "average_time": sum(r.execution_time for r in self.results) / len(self.results) if self.results else 0,
                "average_quality": sum(r.quality_score for r in self.results) / len(self.results) if self.results else 0
            },
            "results": [
                {
                    "name": r.name,
                    "type": r.test_type,
                    "success": r.success,
                    "execution_time": r.execution_time,
                    "data_size": r.data_size,
                    "quality_score": r.quality_score,
                    "extracted_fields": r.extracted_fields,
                    "error": r.error
                }
                for r in self.results
            ]
        }
        
        with open("firecrawl_v3_test_results.json", "w") as f:
            json.dump(results_data, f, indent=2)
        
        console.print(f"\n[green]Results saved to firecrawl_v3_test_results.json[/green]")

def main():
    """Main execution"""
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        console.print("[red]Please set FIRECRAWL_API_KEY in .env file[/red]")
        return
    
    tester = FirecrawlV3Tester(api_key)
    tester.run_all_tests()
    tester.generate_report()

if __name__ == "__main__":
    main()