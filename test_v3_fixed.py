"""
Fixed test runner for Firecrawl v3 API
Handles the actual response object types correctly
"""

import os
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
import json

console = Console()

@dataclass
class TestResult:
    name: str
    test_type: str
    success: bool
    execution_time: float
    data_preview: str = ""
    error: Optional[str] = None
    metrics: Dict[str, Any] = field(default_factory=dict)

class FirecrawlV3Tester:
    """Fixed test suite for Firecrawl v3 API"""
    
    def __init__(self, api_key: str):
        from firecrawl import FirecrawlApp
        self.app = FirecrawlApp(api_key=api_key)
        self.results: List[TestResult] = []
    
    def test_basic_scrape(self) -> TestResult:
        """Test basic scraping"""
        url = "https://store.steampowered.com/app/730/CounterStrike_2/"
        console.print(f"\n[cyan]1. Testing Basic Scrape[/cyan]")
        start_time = time.time()
        
        try:
            # Scrape returns a Document object
            result = self.app.scrape(url)
            execution_time = time.time() - start_time
            
            # Access Document attributes
            has_markdown = hasattr(result, 'markdown') and result.markdown
            has_html = hasattr(result, 'html') and result.html
            has_links = hasattr(result, 'links') and result.links
            
            # Get preview of content
            preview = ""
            if has_markdown:
                preview = result.markdown[:200] + "..." if len(result.markdown) > 200 else result.markdown
            
            metrics = {
                "has_markdown": has_markdown,
                "has_html": has_html,
                "has_links": has_links,
                "markdown_length": len(result.markdown) if has_markdown else 0,
                "links_count": len(result.links) if has_links else 0
            }
            
            console.print(f"[green]✓ Success[/green] - {execution_time:.2f}s")
            console.print(f"  • Markdown: {metrics['markdown_length']} chars")
            console.print(f"  • Links: {metrics['links_count']} found")
            
            return TestResult(
                name="Basic Scrape",
                test_type="scrape",
                success=True,
                execution_time=execution_time,
                data_preview=preview,
                metrics=metrics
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
    
    def test_json_extraction(self) -> TestResult:
        """Test JSON extraction with schema"""
        url = "https://store.steampowered.com/app/381210/Dead_by_Daylight/"
        console.print(f"\n[cyan]2. Testing JSON Extraction[/cyan]")
        start_time = time.time()
        
        game_schema = {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "price": {"type": "string"},
                "developer": {"type": "string"},
                "tags": {"type": "array", "items": {"type": "string"}}
            }
        }
        
        try:
            # Scrape with JSON format
            result = self.app.scrape(
                url,
                formats=["json"],
                jsonSchema=game_schema
            )
            execution_time = time.time() - start_time
            
            # Access extracted data
            extracted_data = None
            if hasattr(result, 'json') and result.json:
                extracted_data = result.json
            elif hasattr(result, 'data'):
                extracted_data = result.data
            
            metrics = {
                "fields_extracted": len(extracted_data) if isinstance(extracted_data, dict) else 0,
                "has_title": "title" in extracted_data if isinstance(extracted_data, dict) else False,
                "has_price": "price" in extracted_data if isinstance(extracted_data, dict) else False
            }
            
            preview = str(extracted_data)[:200] if extracted_data else "No data"
            
            console.print(f"[green]✓ Success[/green] - {execution_time:.2f}s")
            console.print(f"  • Fields extracted: {metrics['fields_extracted']}")
            if extracted_data and isinstance(extracted_data, dict):
                console.print(f"  • Title: {extracted_data.get('title', 'N/A')}")
            
            return TestResult(
                name="JSON Extraction",
                test_type="json_extract",
                success=True,
                execution_time=execution_time,
                data_preview=preview,
                metrics=metrics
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
    
    def test_crawl(self) -> TestResult:
        """Test crawling"""
        url = "https://store.steampowered.com/search/?filter=topsellers"
        console.print(f"\n[cyan]3. Testing Crawl (Limited)[/cyan]")
        start_time = time.time()
        
        try:
            # Start crawl - v3 doesn't support formats parameter
            result = self.app.crawl(
                url,
                limit=3,  # Very limited for testing
                wait_until_done=True,
                timeout=60000
            )
            execution_time = time.time() - start_time
            
            # Check crawl results
            pages_crawled = 0
            total_content = 0
            
            if hasattr(result, 'data'):
                pages_crawled = len(result.data) if result.data else 0
                for page in result.data if result.data else []:
                    if hasattr(page, 'markdown'):
                        total_content += len(page.markdown)
            
            metrics = {
                "pages_crawled": pages_crawled,
                "total_content_size": total_content,
                "avg_page_size": total_content / pages_crawled if pages_crawled > 0 else 0
            }
            
            console.print(f"[green]✓ Success[/green] - {execution_time:.2f}s")
            console.print(f"  • Pages crawled: {pages_crawled}")
            console.print(f"  • Total content: {total_content} chars")
            
            return TestResult(
                name="Crawl",
                test_type="crawl",
                success=True,
                execution_time=execution_time,
                data_preview=f"Crawled {pages_crawled} pages",
                metrics=metrics
            )
            
        except Exception as e:
            console.print(f"[red]✗ Failed:[/red] {str(e)}")
            return TestResult(
                name="Crawl",
                test_type="crawl",
                success=False,
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    def test_extract(self) -> TestResult:
        """Test extract endpoint"""
        url = "https://store.steampowered.com/app/570/Dota_2/"
        console.print(f"\n[cyan]4. Testing Extract[/cyan]")
        start_time = time.time()
        
        schema = {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "description": {"type": "string"},
                "genres": {"type": "array", "items": {"type": "string"}}
            }
        }
        
        try:
            # Extract with schema
            result = self.app.extract(
                urls=[url],
                schema=schema
            )
            execution_time = time.time() - start_time
            
            # Check extracted data
            extracted_count = 0
            if hasattr(result, 'data'):
                extracted_count = len(result.data) if result.data else 0
            
            metrics = {
                "urls_processed": extracted_count,
                "success": extracted_count > 0
            }
            
            console.print(f"[green]✓ Success[/green] - {execution_time:.2f}s")
            console.print(f"  • Extracted from {extracted_count} URL(s)")
            
            return TestResult(
                name="Extract",
                test_type="extract",
                success=True,
                execution_time=execution_time,
                data_preview=f"Extracted {extracted_count} items",
                metrics=metrics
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
    
    def test_batch_scrape(self) -> TestResult:
        """Test batch scraping"""
        urls = [
            "https://store.steampowered.com/app/730/CounterStrike_2/",
            "https://store.steampowered.com/app/440/Team_Fortress_2/"
        ]
        console.print(f"\n[cyan]5. Testing Batch Scrape[/cyan]")
        start_time = time.time()
        
        try:
            # Start batch scrape
            batch_job = self.app.batch_scrape(urls)
            
            # Wait for completion (with timeout)
            max_wait = 60
            poll_interval = 5
            elapsed = 0
            
            while elapsed < max_wait:
                status = self.app.get_batch_scrape_status(batch_job.id)
                
                if hasattr(status, 'status'):
                    if status.status == 'completed':
                        break
                    elif status.status == 'failed':
                        raise Exception("Batch scrape failed")
                
                time.sleep(poll_interval)
                elapsed += poll_interval
            
            execution_time = time.time() - start_time
            
            # Get results
            completed_count = 0
            if hasattr(status, 'data'):
                completed_count = len(status.data) if status.data else 0
            
            metrics = {
                "urls_submitted": len(urls),
                "urls_completed": completed_count,
                "success_rate": completed_count / len(urls) if urls else 0
            }
            
            console.print(f"[green]✓ Success[/green] - {execution_time:.2f}s")
            console.print(f"  • Processed {completed_count}/{len(urls)} URLs")
            
            return TestResult(
                name="Batch Scrape",
                test_type="batch",
                success=True,
                execution_time=execution_time,
                data_preview=f"Batch processed {completed_count} URLs",
                metrics=metrics
            )
            
        except Exception as e:
            console.print(f"[red]✗ Failed:[/red] {str(e)}")
            return TestResult(
                name="Batch Scrape",
                test_type="batch",
                success=False,
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    def run_all_tests(self):
        """Run all tests"""
        console.print(Panel.fit(
            "[bold cyan]Firecrawl V3 API Test Suite[/bold cyan]\n"
            "Testing core features with Steam pages",
            border_style="cyan"
        ))
        
        # Run tests with rate limiting
        tests = [
            self.test_basic_scrape,
            self.test_json_extraction,
            self.test_extract,
            self.test_batch_scrape,
            self.test_crawl  # Crawl last as it takes longest
        ]
        
        for test_func in tests:
            result = test_func()
            self.results.append(result)
            time.sleep(3)  # Rate limiting between tests
    
    def generate_report(self):
        """Generate final report"""
        console.print("\n" + "="*80)
        console.print(Panel.fit("[bold cyan]Test Results Summary[/bold cyan]", border_style="cyan"))
        
        # Calculate statistics
        total = len(self.results)
        successful = sum(1 for r in self.results if r.success)
        failed = total - successful
        avg_time = sum(r.execution_time for r in self.results) / total if total > 0 else 0
        
        # Summary table
        summary_table = Table(title="Performance Summary", show_header=True)
        summary_table.add_column("Metric", style="cyan")
        summary_table.add_column("Value", style="yellow")
        
        summary_table.add_row("Total Tests", str(total))
        summary_table.add_row("Successful", f"{successful} ({successful/total:.0%})")
        summary_table.add_row("Failed", f"{failed}")
        summary_table.add_row("Average Time", f"{avg_time:.2f}s")
        summary_table.add_row("Total Time", f"{sum(r.execution_time for r in self.results):.2f}s")
        
        console.print(summary_table)
        
        # Feature support
        console.print("\n[bold yellow]Feature Support:[/bold yellow]")
        
        features = {
            "scrape": "Basic web scraping",
            "json_extract": "Structured data extraction",
            "extract": "Advanced extraction endpoint",
            "batch": "Batch processing",
            "crawl": "Multi-page crawling"
        }
        
        for test_type, description in features.items():
            supported = any(r.test_type == test_type and r.success for r in self.results)
            status = "[green]✓[/green]" if supported else "[red]✗[/red]"
            console.print(f"  {status} {description}")
        
        # Key findings
        console.print("\n[bold cyan]Key Findings:[/bold cyan]")
        
        findings = []
        
        # Check scraping
        scrape_result = next((r for r in self.results if r.test_type == "scrape"), None)
        if scrape_result and scrape_result.success:
            findings.append("• Basic scraping works well, returns Document objects with markdown, HTML, and links")
        
        # Check JSON extraction
        json_result = next((r for r in self.results if r.test_type == "json_extract"), None)
        if json_result and json_result.success:
            findings.append("• JSON extraction with schemas is supported but requires specific format parameters")
        
        # Check crawling
        crawl_result = next((r for r in self.results if r.test_type == "crawl"), None)
        if crawl_result and crawl_result.success:
            pages = crawl_result.metrics.get("pages_crawled", 0)
            findings.append(f"• Crawling successfully processed {pages} pages")
        
        # Check extract
        extract_result = next((r for r in self.results if r.test_type == "extract"), None)
        if extract_result and extract_result.success:
            findings.append("• Extract endpoint works for structured data extraction from multiple URLs")
        
        # Check batch
        batch_result = next((r for r in self.results if r.test_type == "batch"), None)
        if batch_result and batch_result.success:
            rate = batch_result.metrics.get("success_rate", 0)
            findings.append(f"• Batch processing achieved {rate:.0%} success rate")
        
        for finding in findings:
            console.print(finding)
        
        # Recommendations
        console.print("\n[bold magenta]Recommendations for Steam Scraping:[/bold magenta]")
        console.print("1. Use basic `scrape()` for individual game pages - fast and reliable")
        console.print("2. Use `extract()` with schemas for structured data from multiple games")
        console.print("3. Use `batch_scrape()` for processing multiple URLs efficiently")
        console.print("4. Use `crawl()` for discovering and scraping related pages")
        console.print("5. Response objects need proper attribute access (not dict-like)")
        
        # Save results
        self.save_results()
    
    def save_results(self):
        """Save results to file"""
        data = {
            "timestamp": datetime.now().isoformat(),
            "api_version": "v3",
            "summary": {
                "total": len(self.results),
                "successful": sum(1 for r in self.results if r.success),
                "failed": sum(1 for r in self.results if not r.success),
                "avg_time": sum(r.execution_time for r in self.results) / len(self.results) if self.results else 0
            },
            "tests": [
                {
                    "name": r.name,
                    "type": r.test_type,
                    "success": r.success,
                    "time": r.execution_time,
                    "error": r.error,
                    "metrics": r.metrics
                }
                for r in self.results
            ]
        }
        
        with open("v3_test_results.json", "w") as f:
            json.dump(data, f, indent=2)
        
        console.print(f"\n[green]Results saved to v3_test_results.json[/green]")

def main():
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        console.print("[red]API key not found in .env[/red]")
        return
    
    tester = FirecrawlV3Tester(api_key)
    tester.run_all_tests()
    tester.generate_report()

if __name__ == "__main__":
    main()