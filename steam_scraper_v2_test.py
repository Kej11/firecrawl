"""
Steam Scraper Test Suite for Firecrawl V2
Tests v2 features including smart crawling, extract endpoint, and enhanced scraping
"""

import json
import time
import asyncio
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict, field
from enum import Enum
import os

# You'll need to install: pip install firecrawl-py>=2.0.0 pandas rich python-dotenv
from firecrawl import FirecrawlApp
import pandas as pd
from rich.console import Console
from rich.table import Table
from rich.progress import track, Progress, SpinnerColumn, TextColumn, BarColumn, TimeRemainingColumn
from rich import print as rprint
from rich.panel import Panel
from rich.layout import Layout
from rich.syntax import Syntax

# Initialize console for pretty output
console = Console()

class TestType(Enum):
    """Different test types for v2 features"""
    SCRAPE_BASIC = "scrape_basic"
    SCRAPE_ADVANCED = "scrape_advanced"
    SMART_CRAWL = "smart_crawl"
    EXTRACT_SINGLE = "extract_single"
    EXTRACT_DOMAIN = "extract_domain"
    EXTRACT_PROMPT = "extract_prompt"
    BATCH_SCRAPE = "batch_scrape"
    SCREENSHOT = "screenshot"
    SUMMARY = "summary"

@dataclass
class V2TestCase:
    """Test case for Firecrawl v2 features"""
    name: str
    test_type: TestType
    urls: List[str]
    description: str
    config: Dict[str, Any]
    expected_outputs: List[str] = field(default_factory=list)
    
@dataclass 
class V2TestResult:
    """Results from a v2 test"""
    test_case: V2TestCase
    success: bool
    data: Optional[Any]
    execution_time: float
    data_size: int = 0
    error: Optional[str] = None
    quality_metrics: Dict[str, float] = field(default_factory=dict)

class FirecrawlV2Tester:
    """Test suite for Firecrawl v2 features on Steam pages"""
    
    def __init__(self, api_key: str):
        """Initialize with API key"""
        self.app = FirecrawlApp(api_key=api_key)
        self.results: List[V2TestResult] = []
        
        # Steam-specific schemas for v2
        self.game_schema = {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "appId": {"type": "string"}, 
                "price": {
                    "type": "object",
                    "properties": {
                        "current": {"type": "number"},
                        "original": {"type": "number"},
                        "discount": {"type": "number"}
                    }
                },
                "reviews": {
                    "type": "object",
                    "properties": {
                        "summary": {"type": "string"},
                        "score": {"type": "number"},
                        "count": {"type": "number"}
                    }
                },
                "developer": {"type": "string"},
                "publisher": {"type": "string"},
                "releaseDate": {"type": "string"},
                "tags": {"type": "array", "items": {"type": "string"}},
                "genres": {"type": "array", "items": {"type": "string"}},
                "description": {"type": "string"}
            },
            "required": ["title", "appId"]
        }
        
        self.game_list_schema = {
            "type": "object",
            "properties": {
                "games": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string"},
                            "url": {"type": "string"},
                            "price": {"type": "string"},
                            "discount": {"type": "string"}
                        }
                    }
                },
                "totalCount": {"type": "number"}
            }
        }
        
        # Define v2 test cases
        self.test_cases = self._create_test_cases()
    
    def _create_test_cases(self) -> List[V2TestCase]:
        """Create comprehensive v2 test cases"""
        return [
            # Basic Scrape Tests (v2 format)
            V2TestCase(
                name="V2 Basic Game Scrape",
                test_type=TestType.SCRAPE_BASIC,
                urls=["https://store.steampowered.com/app/730/CounterStrike_2/"],
                description="Test basic v2 scrape with new format options",
                config={
                    "formats": ["markdown", "links", "html"]
                },
                expected_outputs=["markdown", "links", "html"]
            ),
            
            # Advanced Scrape with v2 JSON format
            V2TestCase(
                name="V2 JSON Schema Extraction",
                test_type=TestType.SCRAPE_ADVANCED,
                urls=["https://store.steampowered.com/app/381210/Dead_by_Daylight/"],
                description="Test v2 JSON extraction with schema",
                config={
                    "formats": [
                        "markdown",
                        {
                            "type": "json",
                            "schema": self.game_schema
                        }
                    ],
                    "actions": [
                        {"type": "wait", "milliseconds": 2000},
                        {"type": "scroll", "direction": "down", "amount": 500}
                    ]
                },
                expected_outputs=["markdown", "json"]
            ),
            
            # Smart Crawl with Natural Language
            V2TestCase(
                name="Smart Crawl - Top Sellers",
                test_type=TestType.SMART_CRAWL,
                urls=["https://store.steampowered.com/search/?filter=topsellers"],
                description="Use v2 smart crawling with natural language prompt",
                config={
                    "prompt": "Find all game titles, prices, and discounts from the top selling games. Follow links to get detailed information about each game including reviews and system requirements.",
                    "limit": 10,
                    "maxDiscoveryDepth": 2,
                    "formats": ["markdown", {
                        "type": "json",
                        "prompt": "Extract game information including title, price, discount, and reviews"
                    }]
                },
                expected_outputs=["crawl_results"]
            ),
            
            # Smart Crawl for Franchise
            V2TestCase(
                name="Smart Crawl - Game Franchise",
                test_type=TestType.SMART_CRAWL,
                urls=["https://store.steampowered.com/franchise/CallofDuty"],
                description="Crawl entire game franchise with smart selection",
                config={
                    "prompt": "Find all Call of Duty games in this franchise. For each game, extract the title, price, release date, and user reviews.",
                    "limit": 20,
                    "maxDiscoveryDepth": 2,
                    "includePaths": ["/app/*"],
                    "formats": [{
                        "type": "json",
                        "schema": self.game_schema
                    }]
                },
                expected_outputs=["crawl_results"]
            ),
            
            # Extract Endpoint - Single URL
            V2TestCase(
                name="Extract Single Game",
                test_type=TestType.EXTRACT_SINGLE,
                urls=["https://store.steampowered.com/app/1245620/ELDEN_RING/"],
                description="Test extract endpoint on single game page",
                config={
                    "schema": self.game_schema,
                    "prompt": "Extract detailed game information including all pricing, reviews, system requirements, and media"
                },
                expected_outputs=["extracted_data"]
            ),
            
            # Extract Endpoint - Domain Pattern
            V2TestCase(
                name="Extract Domain Pattern",
                test_type=TestType.EXTRACT_DOMAIN,
                urls=["https://store.steampowered.com/app/*"],
                description="Extract from multiple games using URL pattern",
                config={
                    "schema": self.game_schema,
                    "limit": 5,
                    "prompt": "Extract game information from Steam store pages"
                },
                expected_outputs=["extracted_data"]
            ),
            
            # Extract with Prompt Only
            V2TestCase(
                name="Extract Prompt-Based",
                test_type=TestType.EXTRACT_PROMPT,
                urls=["https://store.steampowered.com/search/?term=survival"],
                description="Extract using only natural language prompt",
                config={
                    "prompt": """
                    Find all survival games on this page and extract:
                    - Game titles and their Steam URLs
                    - Current prices and any discounts
                    - User review scores
                    - Release dates
                    - Main tags/genres
                    Group the results by price range (under $20, $20-40, over $40)
                    """
                },
                expected_outputs=["extracted_data"]
            ),
            
            # Batch Scrape Test
            V2TestCase(
                name="Batch Scrape Multiple Games",
                test_type=TestType.BATCH_SCRAPE,
                urls=[
                    "https://store.steampowered.com/app/730/CounterStrike_2/",
                    "https://store.steampowered.com/app/570/Dota_2/",
                    "https://store.steampowered.com/app/440/Team_Fortress_2/"
                ],
                description="Test batch scraping of multiple game pages",
                config={
                    "formats": ["markdown", {
                        "type": "json",
                        "schema": self.game_schema
                    }]
                },
                expected_outputs=["batch_results"]
            ),
            
            # Screenshot Test
            V2TestCase(
                name="Game Page Screenshots",
                test_type=TestType.SCREENSHOT,
                urls=["https://store.steampowered.com/app/1091500/Cyberpunk_2077/"],
                description="Test v2 screenshot capabilities",
                config={
                    "formats": [
                        "markdown",
                        {
                            "type": "screenshot",
                            "fullPage": True,
                            "quality": 90
                        }
                    ],
                    "actions": [
                        {"type": "wait", "milliseconds": 3000}
                    ]
                },
                expected_outputs=["markdown", "screenshot"]
            ),
            
            # Summary Format Test
            V2TestCase(
                name="Game Page Summary",
                test_type=TestType.SUMMARY,
                urls=["https://store.steampowered.com/app/292030/The_Witcher_3_Wild_Hunt/"],
                description="Test v2 summary format for quick insights",
                config={
                    "formats": ["summary", "markdown"]
                },
                expected_outputs=["summary", "markdown"]
            ),
            
            # SteamDB with Extract
            V2TestCase(
                name="SteamDB Price History Extract",
                test_type=TestType.EXTRACT_SINGLE,
                urls=["https://steamdb.info/app/730/"],
                description="Extract complex data from SteamDB",
                config={
                    "prompt": """
                    Extract from this SteamDB page:
                    - Current and historical player counts
                    - Price history across different regions
                    - Recent update history
                    - Steam chart rankings
                    Format as structured data with timestamps
                    """,
                    "enableWebSearch": True
                },
                expected_outputs=["extracted_data"]
            )
        ]
    
    async def test_scrape_v2(self, test_case: V2TestCase) -> V2TestResult:
        """Test v2 scrape endpoint"""
        start_time = time.time()
        
        try:
            response = self.app.scrape_url(
                test_case.urls[0],
                params=test_case.config
            )
            
            # Validate response has expected formats
            missing_formats = []
            for expected in test_case.expected_outputs:
                if expected not in response:
                    missing_formats.append(expected)
            
            result = V2TestResult(
                test_case=test_case,
                success=len(missing_formats) == 0,
                data=response,
                execution_time=time.time() - start_time,
                data_size=len(json.dumps(response)) if response else 0
            )
            
            # Calculate quality metrics
            result.quality_metrics = self._calculate_v2_quality(response, test_case)
            
            return result
            
        except Exception as e:
            return V2TestResult(
                test_case=test_case,
                success=False,
                data=None,
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    async def test_smart_crawl(self, test_case: V2TestCase) -> V2TestResult:
        """Test v2 smart crawling with natural language"""
        start_time = time.time()
        
        try:
            # Start crawl job
            crawl_job = self.app.crawl_url(
                test_case.urls[0],
                params=test_case.config,
                wait_until_done=False
            )
            
            console.print(f"[yellow]Crawl job started: {crawl_job.get('id')}[/yellow]")
            
            # Poll for completion
            max_wait = 120  # 2 minutes max
            poll_interval = 5
            elapsed = 0
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TimeRemainingColumn(),
            ) as progress:
                task = progress.add_task("Crawling...", total=max_wait)
                
                while elapsed < max_wait:
                    status = self.app.check_crawl_status(crawl_job['id'])
                    
                    if status.get('status') == 'completed':
                        data = status.get('data', [])
                        
                        return V2TestResult(
                            test_case=test_case,
                            success=True,
                            data=data,
                            execution_time=time.time() - start_time,
                            data_size=len(json.dumps(data)),
                            quality_metrics={
                                "pages_crawled": len(data),
                                "avg_content_length": sum(len(str(d)) for d in data) / len(data) if data else 0
                            }
                        )
                    
                    elif status.get('status') == 'failed':
                        return V2TestResult(
                            test_case=test_case,
                            success=False,
                            data=None,
                            execution_time=time.time() - start_time,
                            error=status.get('error', 'Crawl failed')
                        )
                    
                    await asyncio.sleep(poll_interval)
                    elapsed += poll_interval
                    progress.update(task, advance=poll_interval)
            
            return V2TestResult(
                test_case=test_case,
                success=False,
                data=None,
                execution_time=time.time() - start_time,
                error="Crawl timed out"
            )
            
        except Exception as e:
            return V2TestResult(
                test_case=test_case,
                success=False,
                data=None,
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    async def test_extract(self, test_case: V2TestCase) -> V2TestResult:
        """Test v2 extract endpoint"""
        start_time = time.time()
        
        try:
            # Prepare extract parameters
            params = {
                "urls": test_case.urls,
                **test_case.config
            }
            
            # Start extraction job
            extract_job = self.app.extract(params)
            
            # Check if synchronous response
            if 'data' in extract_job:
                data = extract_job['data']
            else:
                # Poll for async completion
                job_id = extract_job.get('id')
                console.print(f"[yellow]Extract job started: {job_id}[/yellow]")
                
                # Wait for completion
                max_attempts = 24  # 2 minutes with 5 second intervals
                for _ in range(max_attempts):
                    status = self.app.check_extract_status(job_id)
                    
                    if status.get('status') == 'completed':
                        data = status.get('data')
                        break
                    elif status.get('status') == 'failed':
                        raise Exception(status.get('error', 'Extract failed'))
                    
                    await asyncio.sleep(5)
                else:
                    raise Exception("Extract timed out")
            
            return V2TestResult(
                test_case=test_case,
                success=True,
                data=data,
                execution_time=time.time() - start_time,
                data_size=len(json.dumps(data)),
                quality_metrics=self._calculate_extract_quality(data)
            )
            
        except Exception as e:
            return V2TestResult(
                test_case=test_case,
                success=False,
                data=None,
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    async def test_batch_scrape(self, test_case: V2TestCase) -> V2TestResult:
        """Test v2 batch scraping"""
        start_time = time.time()
        
        try:
            # Start batch job
            batch_job = self.app.batch_scrape_urls(
                test_case.urls,
                params=test_case.config
            )
            
            console.print(f"[yellow]Batch job started: {batch_job.get('id')}[/yellow]")
            
            # Wait for completion
            max_wait = 60
            elapsed = 0
            
            while elapsed < max_wait:
                status = self.app.check_batch_scrape_status(batch_job['id'])
                
                if status.get('status') == 'completed':
                    data = status.get('data', [])
                    
                    return V2TestResult(
                        test_case=test_case,
                        success=True,
                        data=data,
                        execution_time=time.time() - start_time,
                        data_size=len(json.dumps(data)),
                        quality_metrics={
                            "urls_processed": len(data),
                            "success_rate": sum(1 for d in data if d.get('success', False)) / len(data) if data else 0
                        }
                    )
                
                await asyncio.sleep(5)
                elapsed += 5
            
            return V2TestResult(
                test_case=test_case,
                success=False,
                data=None,
                execution_time=time.time() - start_time,
                error="Batch scrape timed out"
            )
            
        except Exception as e:
            return V2TestResult(
                test_case=test_case,
                success=False,
                data=None,
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    def _calculate_v2_quality(self, data: Any, test_case: V2TestCase) -> Dict[str, float]:
        """Calculate quality metrics for v2 responses"""
        metrics = {}
        
        if not data:
            return {"completeness": 0.0}
        
        # Check for expected formats
        format_score = 0
        for expected in test_case.expected_outputs:
            if expected in data:
                format_score += 1
        
        metrics["format_completeness"] = format_score / len(test_case.expected_outputs) if test_case.expected_outputs else 0
        
        # Check JSON extraction quality
        if "json" in data and data["json"]:
            json_data = data["json"]
            metrics["json_fields"] = len(json_data.keys()) if isinstance(json_data, dict) else 0
            metrics["json_completeness"] = self._check_json_completeness(json_data)
        
        # Check content length
        if "markdown" in data:
            metrics["content_length"] = len(data["markdown"])
            metrics["has_content"] = 1.0 if len(data["markdown"]) > 100 else 0.0
        
        # Check links extraction
        if "links" in data:
            metrics["links_found"] = len(data["links"])
        
        return metrics
    
    def _calculate_extract_quality(self, data: Any) -> Dict[str, float]:
        """Calculate quality metrics for extract responses"""
        metrics = {}
        
        if not data:
            return {"has_data": 0.0}
        
        if isinstance(data, list):
            metrics["items_extracted"] = len(data)
            metrics["avg_item_size"] = sum(len(json.dumps(item)) for item in data) / len(data) if data else 0
        elif isinstance(data, dict):
            metrics["fields_extracted"] = len(data.keys())
            metrics["data_depth"] = self._get_dict_depth(data)
        
        metrics["has_data"] = 1.0
        
        return metrics
    
    def _check_json_completeness(self, data: Any) -> float:
        """Check how complete JSON extraction is"""
        if not data:
            return 0.0
        
        total_fields = 0
        filled_fields = 0
        
        def check_fields(obj):
            nonlocal total_fields, filled_fields
            
            if isinstance(obj, dict):
                for key, value in obj.items():
                    total_fields += 1
                    if value and value != "" and value != [] and value != {}:
                        filled_fields += 1
                    if isinstance(value, (dict, list)):
                        check_fields(value)
            elif isinstance(obj, list) and obj:
                check_fields(obj[0])
        
        check_fields(data)
        
        return filled_fields / total_fields if total_fields > 0 else 0.0
    
    def _get_dict_depth(self, d: Any, current_depth: int = 0) -> int:
        """Get maximum depth of nested dictionary"""
        if not isinstance(d, dict):
            return current_depth
        
        if not d:
            return current_depth
        
        return max(self._get_dict_depth(v, current_depth + 1) for v in d.values())
    
    async def run_all_tests(self) -> None:
        """Run all v2 tests"""
        console.print(Panel.fit(
            "[bold cyan]Firecrawl V2 Test Suite[/bold cyan]\n"
            "Testing smart crawling, extract endpoint, and v2 features",
            border_style="cyan"
        ))
        
        for test_case in self.test_cases:
            console.print(f"\n[bold blue]Testing:[/bold blue] {test_case.name}")
            console.print(f"[dim]{test_case.description}[/dim]")
            
            # Route to appropriate test method
            if test_case.test_type in [TestType.SCRAPE_BASIC, TestType.SCRAPE_ADVANCED, TestType.SCREENSHOT, TestType.SUMMARY]:
                result = await self.test_scrape_v2(test_case)
            elif test_case.test_type == TestType.SMART_CRAWL:
                result = await self.test_smart_crawl(test_case)
            elif test_case.test_type in [TestType.EXTRACT_SINGLE, TestType.EXTRACT_DOMAIN, TestType.EXTRACT_PROMPT]:
                result = await self.test_extract(test_case)
            elif test_case.test_type == TestType.BATCH_SCRAPE:
                result = await self.test_batch_scrape(test_case)
            else:
                console.print(f"[red]Unknown test type: {test_case.test_type}[/red]")
                continue
            
            self.results.append(result)
            
            # Display result
            if result.success:
                console.print(f"[green]✓ Success[/green] in {result.execution_time:.2f}s")
                if result.quality_metrics:
                    metrics_str = ", ".join(f"{k}: {v:.2f}" if isinstance(v, float) else f"{k}: {v}" 
                                          for k, v in result.quality_metrics.items())
                    console.print(f"[yellow]Metrics: {metrics_str}[/yellow]")
            else:
                console.print(f"[red]✗ Failed: {result.error}[/red]")
            
            # Rate limiting
            await asyncio.sleep(3)
    
    def generate_report(self) -> None:
        """Generate comprehensive v2 test report"""
        console.print("\n" + "="*80)
        console.print(Panel.fit("[bold cyan]V2 Test Results Summary[/bold cyan]", border_style="cyan"))
        
        # Group results by test type
        by_type = {}
        for result in self.results:
            test_type = result.test_case.test_type.value
            if test_type not in by_type:
                by_type[test_type] = []
            by_type[test_type].append(result)
        
        # Summary table
        summary_table = Table(title="Test Results by Type", show_header=True, header_style="bold magenta")
        summary_table.add_column("Test Type", style="cyan", no_wrap=True)
        summary_table.add_column("Total", justify="center")
        summary_table.add_column("Success", justify="center", style="green")
        summary_table.add_column("Failed", justify="center", style="red")
        summary_table.add_column("Avg Time (s)", justify="center", style="yellow")
        summary_table.add_column("Avg Size (KB)", justify="center")
        
        for test_type, results in by_type.items():
            total = len(results)
            success = sum(1 for r in results if r.success)
            failed = total - success
            avg_time = sum(r.execution_time for r in results) / total if total > 0 else 0
            avg_size = sum(r.data_size for r in results) / total / 1024 if total > 0 else 0
            
            summary_table.add_row(
                test_type,
                str(total),
                str(success),
                str(failed),
                f"{avg_time:.2f}",
                f"{avg_size:.1f}"
            )
        
        console.print(summary_table)
        
        # Detailed results
        details_table = Table(title="Detailed Test Results", show_header=True, header_style="bold blue")
        details_table.add_column("Test Name", style="cyan")
        details_table.add_column("Type", style="blue")
        details_table.add_column("Status", justify="center")
        details_table.add_column("Time (s)", justify="center", style="yellow")
        details_table.add_column("Size (KB)", justify="center")
        details_table.add_column("Key Metrics", style="dim")
        
        for result in self.results:
            status = "[green]✓[/green]" if result.success else "[red]✗[/red]"
            
            # Format key metrics
            if result.quality_metrics:
                key_metrics = ", ".join(f"{k}: {v:.1f}" if isinstance(v, float) else f"{k}: {v}"
                                       for k, v in list(result.quality_metrics.items())[:2])
            else:
                key_metrics = result.error if result.error else "N/A"
            
            details_table.add_row(
                result.test_case.name,
                result.test_case.test_type.value,
                status,
                f"{result.execution_time:.2f}",
                f"{result.data_size / 1024:.1f}",
                key_metrics[:50] + "..." if len(key_metrics) > 50 else key_metrics
            )
        
        console.print(details_table)
        
        # Feature recommendations
        console.print("\n[bold yellow]Feature Recommendations:[/bold yellow]")
        
        recommendations = self._generate_recommendations()
        for rec in recommendations:
            console.print(f"  • {rec}")
        
        # Save results
        self.save_results()
    
    def _generate_recommendations(self) -> List[str]:
        """Generate recommendations based on test results"""
        recommendations = []
        
        # Analyze success rates by type
        by_type = {}
        for result in self.results:
            test_type = result.test_case.test_type
            if test_type not in by_type:
                by_type[test_type] = {"success": 0, "total": 0}
            by_type[test_type]["total"] += 1
            if result.success:
                by_type[test_type]["success"] += 1
        
        # Generate recommendations
        for test_type, stats in by_type.items():
            success_rate = stats["success"] / stats["total"] if stats["total"] > 0 else 0
            
            if test_type == TestType.SMART_CRAWL and success_rate > 0.7:
                recommendations.append("Smart crawling works well for Steam - use natural language prompts for complex navigation")
            elif test_type == TestType.EXTRACT_DOMAIN and success_rate > 0.7:
                recommendations.append("Domain pattern extraction is effective - use for bulk game data collection")
            elif test_type == TestType.BATCH_SCRAPE and success_rate > 0.7:
                recommendations.append("Batch scraping is efficient - use for processing multiple game pages simultaneously")
        
        # Performance recommendations
        avg_time = sum(r.execution_time for r in self.results) / len(self.results) if self.results else 0
        if avg_time < 10:
            recommendations.append("Performance is good - consider increasing batch sizes")
        elif avg_time > 30:
            recommendations.append("Consider using caching (maxAge) to improve performance")
        
        # Data quality recommendations
        if any(r.quality_metrics.get("json_completeness", 0) > 0.8 for r in self.results if r.quality_metrics):
            recommendations.append("JSON schema extraction is highly effective - prioritize for structured data needs")
        
        return recommendations
    
    def save_results(self, filename: str = "steam_v2_test_results.json") -> None:
        """Save v2 test results"""
        results_data = {
            "test_run": datetime.now().isoformat(),
            "firecrawl_version": "v2",
            "summary": {
                "total_tests": len(self.results),
                "successful": sum(1 for r in self.results if r.success),
                "failed": sum(1 for r in self.results if not r.success),
                "test_types": list(set(r.test_case.test_type.value for r in self.results))
            },
            "results": [
                {
                    "name": r.test_case.name,
                    "type": r.test_case.test_type.value,
                    "urls": r.test_case.urls,
                    "success": r.success,
                    "execution_time": r.execution_time,
                    "data_size": r.data_size,
                    "quality_metrics": r.quality_metrics,
                    "error": r.error
                }
                for r in self.results
            ],
            "recommendations": self._generate_recommendations()
        }
        
        with open(filename, 'w') as f:
            json.dump(results_data, f, indent=2)
        
        console.print(f"\n[green]Results saved to {filename}[/green]")

async def main():
    """Main execution"""
    # Load API key
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        console.print("[red]Please set FIRECRAWL_API_KEY in .env file[/red]")
        return
    
    # Create tester
    tester = FirecrawlV2Tester(api_key)
    
    # Display menu
    console.print(Panel.fit(
        "[bold cyan]Firecrawl V2 Steam Test Suite[/bold cyan]\n\n"
        "[1] Run all v2 tests\n"
        "[2] Test smart crawling only\n"
        "[3] Test extract endpoint only\n"
        "[4] Test specific feature\n"
        "[5] Quick test (first 3 tests)",
        border_style="cyan"
    ))
    
    choice = input("\nSelect option (1-5): ")
    
    if choice == "1":
        await tester.run_all_tests()
        tester.generate_report()
    
    elif choice == "2":
        # Filter for smart crawl tests
        tester.test_cases = [tc for tc in tester.test_cases if tc.test_type == TestType.SMART_CRAWL]
        await tester.run_all_tests()
        tester.generate_report()
    
    elif choice == "3":
        # Filter for extract tests
        tester.test_cases = [tc for tc in tester.test_cases if "EXTRACT" in tc.test_type.name]
        await tester.run_all_tests()
        tester.generate_report()
    
    elif choice == "4":
        console.print("\nAvailable test types:")
        for tt in TestType:
            console.print(f"  • {tt.value}")
        
        test_type = input("\nEnter test type: ")
        tester.test_cases = [tc for tc in tester.test_cases if tc.test_type.value == test_type]
        
        if tester.test_cases:
            await tester.run_all_tests()
            tester.generate_report()
        else:
            console.print(f"[red]No tests found for type: {test_type}[/red]")
    
    elif choice == "5":
        # Quick test
        tester.test_cases = tester.test_cases[:3]
        await tester.run_all_tests()
        tester.generate_report()

if __name__ == "__main__":
    asyncio.run(main())