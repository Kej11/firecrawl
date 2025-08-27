"""
Steam Scraper Test Suite for Firecrawl
Tests various Steam page types to evaluate data extraction quality
"""

import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum
import os

# You'll need to install: pip install firecrawl-py pandas rich
from firecrawl import FirecrawlApp
import pandas as pd
from rich.console import Console
from rich.table import Table
from rich.progress import track
from rich import print as rprint

# Initialize console for pretty output
console = Console()

class PageType(Enum):
    """Different types of Steam pages to test"""
    GAME_DETAIL = "game_detail"
    GAME_LIST = "game_list"
    SEARCH_RESULTS = "search_results"
    STEAMDB_CHARTS = "steamdb_charts"
    STEAMDB_SALES = "steamdb_sales"
    BUNDLE_PAGE = "bundle_page"
    DLC_PAGE = "dlc_page"
    FRANCHISE_PAGE = "franchise_page"

@dataclass
class TestCase:
    """Represents a single test case"""
    name: str
    url: str
    page_type: PageType
    expected_fields: List[str]
    description: str

@dataclass
class TestResult:
    """Stores results from a test"""
    test_case: TestCase
    success: bool
    extracted_data: Optional[Dict]
    missing_fields: List[str]
    extraction_time: float
    error_message: Optional[str] = None
    data_quality_score: float = 0.0

class SteamScraperTester:
    """Main test orchestrator for Steam scraping"""
    
    def __init__(self, api_key: str):
        """Initialize the tester with Firecrawl API key"""
        self.app = FirecrawlApp(api_key=api_key)
        self.test_results: List[TestResult] = []
        
        # Define schemas for different page types
        self.schemas = {
            PageType.GAME_DETAIL: {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "appId": {"type": "string"},
                    "price": {
                        "type": "object",
                        "properties": {
                            "current": {"type": "number"},
                            "original": {"type": "number"},
                            "discount_percentage": {"type": "number"}
                        }
                    },
                    "reviews": {
                        "type": "object",
                        "properties": {
                            "summary": {"type": "string"},
                            "total_count": {"type": "number"},
                            "positive_percentage": {"type": "number"}
                        }
                    },
                    "tags": {"type": "array", "items": {"type": "string"}},
                    "release_date": {"type": "string"},
                    "developer": {"type": "string"},
                    "publisher": {"type": "string"},
                    "description": {"type": "string"},
                    "system_requirements": {
                        "type": "object",
                        "properties": {
                            "minimum": {"type": "string"},
                            "recommended": {"type": "string"}
                        }
                    },
                    "categories": {"type": "array", "items": {"type": "string"}},
                    "genres": {"type": "array", "items": {"type": "string"}},
                    "metacritic_score": {"type": "number"},
                    "screenshots": {"type": "array", "items": {"type": "string"}},
                    "videos": {"type": "array", "items": {"type": "string"}}
                }
            },
            PageType.GAME_LIST: {
                "type": "object",
                "properties": {
                    "games": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "title": {"type": "string"},
                                "url": {"type": "string"},
                                "appId": {"type": "string"},
                                "price": {"type": "string"},
                                "discount": {"type": "string"},
                                "tags": {"type": "array", "items": {"type": "string"}},
                                "release_date": {"type": "string"},
                                "review_summary": {"type": "string"}
                            }
                        }
                    },
                    "total_results": {"type": "number"},
                    "page_info": {
                        "type": "object",
                        "properties": {
                            "current_page": {"type": "number"},
                            "has_next": {"type": "boolean"}
                        }
                    }
                }
            },
            PageType.STEAMDB_CHARTS: {
                "type": "object",
                "properties": {
                    "game_title": {"type": "string"},
                    "current_players": {"type": "number"},
                    "peak_today": {"type": "number"},
                    "all_time_peak": {"type": "number"},
                    "price_history": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "date": {"type": "string"},
                                "price": {"type": "number"}
                            }
                        }
                    },
                    "player_chart_data": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "timestamp": {"type": "string"},
                                "players": {"type": "number"}
                            }
                        }
                    }
                }
            },
            PageType.STEAMDB_SALES: {
                "type": "object",
                "properties": {
                    "sales": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "title": {"type": "string"},
                                "discount": {"type": "string"},
                                "current_price": {"type": "string"},
                                "original_price": {"type": "string"},
                                "lowest_price": {"type": "string"},
                                "rating": {"type": "string"},
                                "ends_in": {"type": "string"}
                            }
                        }
                    }
                }
            }
        }
        
        # Define test cases
        self.test_cases = [
            # Individual game pages
            TestCase(
                name="Popular AAA Game",
                url="https://store.steampowered.com/app/381210/Dead_by_Daylight/",
                page_type=PageType.GAME_DETAIL,
                expected_fields=["title", "price", "reviews", "developer", "tags"],
                description="Test extraction from a popular multiplayer game"
            ),
            TestCase(
                name="Free to Play Game",
                url="https://store.steampowered.com/app/730/CounterStrike_2/",
                page_type=PageType.GAME_DETAIL,
                expected_fields=["title", "reviews", "developer", "tags", "system_requirements"],
                description="Test F2P game with different price structure"
            ),
            TestCase(
                name="Early Access Game",
                url="https://store.steampowered.com/app/1203620/Enshrouded/",
                page_type=PageType.GAME_DETAIL,
                expected_fields=["title", "price", "reviews", "tags", "release_date"],
                description="Test Early Access game with special badges"
            ),
            
            # List pages
            TestCase(
                name="Popular Wishlist",
                url="https://store.steampowered.com/search/?filter=popularwishlist",
                page_type=PageType.GAME_LIST,
                expected_fields=["games", "total_results"],
                description="Test list extraction from wishlist page"
            ),
            TestCase(
                name="Top Sellers",
                url="https://store.steampowered.com/search/?filter=topsellers",
                page_type=PageType.GAME_LIST,
                expected_fields=["games"],
                description="Test extraction from top sellers list"
            ),
            TestCase(
                name="New Releases",
                url="https://store.steampowered.com/explore/new/",
                page_type=PageType.GAME_LIST,
                expected_fields=["games"],
                description="Test extraction from new releases"
            ),
            
            # SteamDB pages
            TestCase(
                name="SteamDB Game Charts",
                url="https://steamdb.info/app/3612060/charts/",
                page_type=PageType.STEAMDB_CHARTS,
                expected_fields=["game_title", "current_players", "peak_today"],
                description="Test SteamDB charts extraction"
            ),
            TestCase(
                name="SteamDB Sales",
                url="https://steamdb.info/sales/",
                page_type=PageType.STEAMDB_SALES,
                expected_fields=["sales"],
                description="Test SteamDB sales page extraction"
            )
        ]
    
    def test_single_scrape(self, test_case: TestCase) -> TestResult:
        """Test a single page scrape"""
        console.print(f"\n[bold blue]Testing:[/bold blue] {test_case.name}")
        console.print(f"[dim]URL: {test_case.url}[/dim]")
        
        start_time = time.time()
        result = TestResult(
            test_case=test_case,
            success=False,
            extracted_data=None,
            missing_fields=[],
            extraction_time=0
        )
        
        try:
            # Determine extraction strategy based on page type
            if test_case.page_type in [PageType.GAME_DETAIL, PageType.STEAMDB_CHARTS]:
                # Single page with structured extraction
                response = self.app.scrape_url(
                    test_case.url,
                    params={
                        'formats': ['markdown', 'links', 'html'],
                        'onlyMainContent': True,
                        'waitFor': 2000,  # Wait for dynamic content
                        'actions': [
                            {'type': 'wait', 'milliseconds': 1000},
                            {'type': 'scroll', 'direction': 'down', 'amount': 500}
                        ]
                    }
                )
                
                # Also try with JSON extraction
                if test_case.page_type in self.schemas:
                    json_response = self.app.scrape_url(
                        test_case.url,
                        params={
                            'formats': ['json'],
                            'jsonSchema': self.schemas[test_case.page_type],
                            'onlyMainContent': True
                        }
                    )
                    if 'json' in json_response:
                        result.extracted_data = json_response['json']
                else:
                    result.extracted_data = {
                        'markdown': response.get('markdown', ''),
                        'links': response.get('links', []),
                        'html_length': len(response.get('html', ''))
                    }
                    
            elif test_case.page_type in [PageType.GAME_LIST, PageType.STEAMDB_SALES]:
                # List pages - use crawl with limit
                response = self.app.scrape_url(
                    test_case.url,
                    params={
                        'formats': ['json'],
                        'jsonSchema': self.schemas.get(test_case.page_type),
                        'onlyMainContent': True,
                        'waitFor': 3000,
                        'actions': [
                            {'type': 'wait', 'milliseconds': 2000},
                            {'type': 'scroll', 'direction': 'down', 'amount': 1000}
                        ]
                    }
                )
                result.extracted_data = response.get('json', {})
            
            result.extraction_time = time.time() - start_time
            
            # Validate extracted fields
            if result.extracted_data:
                result.success = True
                extracted_keys = self._get_all_keys(result.extracted_data)
                result.missing_fields = [
                    field for field in test_case.expected_fields 
                    if field not in extracted_keys
                ]
                
                # Calculate data quality score
                result.data_quality_score = self._calculate_quality_score(
                    result.extracted_data, 
                    test_case.expected_fields
                )
                
                console.print(f"[green]✓ Success[/green] - Extracted in {result.extraction_time:.2f}s")
                console.print(f"[yellow]Quality Score: {result.data_quality_score:.1%}[/yellow]")
                
                if result.missing_fields:
                    console.print(f"[orange3]Missing fields: {', '.join(result.missing_fields)}[/orange3]")
            else:
                result.success = False
                result.error_message = "No data extracted"
                console.print(f"[red]✗ Failed - No data extracted[/red]")
                
        except Exception as e:
            result.success = False
            result.error_message = str(e)
            result.extraction_time = time.time() - start_time
            console.print(f"[red]✗ Error: {e}[/red]")
        
        return result
    
    def test_with_different_strategies(self, test_case: TestCase) -> Dict[str, TestResult]:
        """Test the same URL with different extraction strategies"""
        strategies = {
            "markdown_only": {
                'formats': ['markdown'],
                'onlyMainContent': True
            },
            "full_json": {
                'formats': ['json'],
                'jsonSchema': self.schemas.get(test_case.page_type),
                'onlyMainContent': False
            },
            "with_actions": {
                'formats': ['json'],
                'jsonSchema': self.schemas.get(test_case.page_type),
                'actions': [
                    {'type': 'wait', 'milliseconds': 3000},
                    {'type': 'scroll', 'direction': 'down', 'amount': 1000},
                    {'type': 'wait', 'milliseconds': 1000}
                ],
                'onlyMainContent': True
            },
            "prompt_based": {
                'formats': ['json'],
                'extractorPrompt': self._get_extraction_prompt(test_case.page_type),
                'onlyMainContent': True
            }
        }
        
        results = {}
        for strategy_name, params in strategies.items():
            console.print(f"\n[cyan]Testing strategy: {strategy_name}[/cyan]")
            
            # Create a modified test case for this strategy
            modified_case = TestCase(
                name=f"{test_case.name} - {strategy_name}",
                url=test_case.url,
                page_type=test_case.page_type,
                expected_fields=test_case.expected_fields,
                description=f"{test_case.description} using {strategy_name} strategy"
            )
            
            # Run the test with specific parameters
            start_time = time.time()
            try:
                response = self.app.scrape_url(test_case.url, params=params)
                
                result = TestResult(
                    test_case=modified_case,
                    success=True,
                    extracted_data=response,
                    missing_fields=[],
                    extraction_time=time.time() - start_time
                )
                
                # Calculate quality score
                if 'json' in response:
                    result.data_quality_score = self._calculate_quality_score(
                        response['json'],
                        test_case.expected_fields
                    )
                
            except Exception as e:
                result = TestResult(
                    test_case=modified_case,
                    success=False,
                    extracted_data=None,
                    missing_fields=test_case.expected_fields,
                    extraction_time=time.time() - start_time,
                    error_message=str(e)
                )
            
            results[strategy_name] = result
            
        return results
    
    def _get_extraction_prompt(self, page_type: PageType) -> str:
        """Get appropriate extraction prompt for page type"""
        prompts = {
            PageType.GAME_DETAIL: """
                Extract the following information from this Steam game page:
                - Game title and Steam App ID
                - Current price and any discount information
                - User reviews (summary, count, positive percentage)
                - Developer and publisher names
                - Release date
                - Game tags and genres
                - System requirements (minimum and recommended)
                - Game description
                - Metacritic score if available
            """,
            PageType.GAME_LIST: """
                Extract a list of games from this page including:
                - Game titles and their Steam URLs
                - Current prices and discounts
                - Review summaries
                - Tags for each game
                - Total number of results if shown
            """,
            PageType.STEAMDB_CHARTS: """
                Extract chart data including:
                - Game title
                - Current player count
                - Peak players today
                - All-time peak
                - Recent player count history
                - Price history if available
            """,
            PageType.STEAMDB_SALES: """
                Extract sales information including:
                - Game titles on sale
                - Discount percentages
                - Current and original prices
                - Lowest historical price
                - Sale end time
                - User ratings
            """
        }
        return prompts.get(page_type, "Extract all relevant information from this page")
    
    def _get_all_keys(self, data: Any, prefix: str = "") -> set:
        """Recursively get all keys from nested dict/list structure"""
        keys = set()
        
        if isinstance(data, dict):
            for key, value in data.items():
                full_key = f"{prefix}.{key}" if prefix else key
                keys.add(key)  # Add just the key name
                keys.update(self._get_all_keys(value, full_key))
        elif isinstance(data, list) and data:
            keys.update(self._get_all_keys(data[0], prefix))
            
        return keys
    
    def _calculate_quality_score(self, data: Dict, expected_fields: List[str]) -> float:
        """Calculate a quality score for extracted data"""
        if not data:
            return 0.0
        
        score = 0.0
        total_weight = 0.0
        
        # Check for expected fields (40% weight)
        extracted_keys = self._get_all_keys(data)
        fields_found = sum(1 for field in expected_fields if field in extracted_keys)
        field_score = fields_found / len(expected_fields) if expected_fields else 1.0
        score += field_score * 0.4
        total_weight += 0.4
        
        # Check for non-empty values (30% weight)
        non_empty_values = self._count_non_empty_values(data)
        total_values = self._count_total_values(data)
        if total_values > 0:
            value_score = non_empty_values / total_values
            score += value_score * 0.3
            total_weight += 0.3
        
        # Check data depth (15% weight)
        depth = self._get_data_depth(data)
        depth_score = min(depth / 3, 1.0)  # Normalize to max depth of 3
        score += depth_score * 0.15
        total_weight += 0.15
        
        # Check for arrays with items (15% weight)
        array_score = self._check_arrays_populated(data)
        score += array_score * 0.15
        total_weight += 0.15
        
        return score / total_weight if total_weight > 0 else 0.0
    
    def _count_non_empty_values(self, data: Any) -> int:
        """Count non-empty values in data structure"""
        count = 0
        
        if isinstance(data, dict):
            for value in data.values():
                if value and value != "" and value != []:
                    count += 1
                if isinstance(value, (dict, list)):
                    count += self._count_non_empty_values(value)
        elif isinstance(data, list):
            for item in data:
                count += self._count_non_empty_values(item)
                
        return count
    
    def _count_total_values(self, data: Any) -> int:
        """Count total values in data structure"""
        count = 0
        
        if isinstance(data, dict):
            count += len(data)
            for value in data.values():
                if isinstance(value, (dict, list)):
                    count += self._count_total_values(value)
        elif isinstance(data, list):
            for item in data:
                count += self._count_total_values(item)
                
        return count
    
    def _get_data_depth(self, data: Any, current_depth: int = 0) -> int:
        """Get maximum depth of data structure"""
        if not isinstance(data, (dict, list)):
            return current_depth
        
        if isinstance(data, dict):
            if not data:
                return current_depth
            return max(self._get_data_depth(v, current_depth + 1) for v in data.values())
        elif isinstance(data, list):
            if not data:
                return current_depth
            return max(self._get_data_depth(item, current_depth + 1) for item in data)
    
    def _check_arrays_populated(self, data: Any) -> float:
        """Check if arrays in the data have items"""
        arrays_found = 0
        arrays_populated = 0
        
        if isinstance(data, dict):
            for value in data.values():
                if isinstance(value, list):
                    arrays_found += 1
                    if len(value) > 0:
                        arrays_populated += 1
                elif isinstance(value, dict):
                    sub_score = self._check_arrays_populated(value)
                    arrays_found += 1
                    arrays_populated += sub_score
        elif isinstance(data, list):
            arrays_found = 1
            arrays_populated = 1 if len(data) > 0 else 0
            
        return arrays_populated / arrays_found if arrays_found > 0 else 1.0
    
    def run_all_tests(self) -> None:
        """Run all test cases"""
        console.print("\n[bold green]Starting Steam Scraper Test Suite[/bold green]")
        console.print(f"Testing {len(self.test_cases)} pages\n")
        
        for test_case in track(self.test_cases, description="Running tests..."):
            result = self.test_single_scrape(test_case)
            self.test_results.append(result)
            time.sleep(2)  # Be respectful with rate limiting
    
    def run_strategy_comparison(self, test_case_name: str) -> None:
        """Run strategy comparison for a specific test case"""
        test_case = next((tc for tc in self.test_cases if tc.name == test_case_name), None)
        
        if not test_case:
            console.print(f"[red]Test case '{test_case_name}' not found[/red]")
            return
        
        console.print(f"\n[bold cyan]Strategy Comparison for: {test_case.name}[/bold cyan]")
        results = self.test_with_different_strategies(test_case)
        
        # Display comparison table
        table = Table(title="Strategy Comparison Results")
        table.add_column("Strategy", style="cyan")
        table.add_column("Success", style="green")
        table.add_column("Time (s)", style="yellow")
        table.add_column("Quality Score", style="magenta")
        table.add_column("Missing Fields", style="red")
        
        for strategy_name, result in results.items():
            table.add_row(
                strategy_name,
                "✓" if result.success else "✗",
                f"{result.extraction_time:.2f}",
                f"{result.data_quality_score:.1%}",
                ", ".join(result.missing_fields) if result.missing_fields else "None"
            )
        
        console.print(table)
    
    def generate_report(self) -> None:
        """Generate a comprehensive test report"""
        console.print("\n[bold cyan]Test Results Summary[/bold cyan]\n")
        
        # Overall statistics
        total_tests = len(self.test_results)
        successful_tests = sum(1 for r in self.test_results if r.success)
        avg_time = sum(r.extraction_time for r in self.test_results) / total_tests if total_tests > 0 else 0
        avg_quality = sum(r.data_quality_score for r in self.test_results) / total_tests if total_tests > 0 else 0
        
        # Summary table
        summary_table = Table(title="Overall Summary")
        summary_table.add_column("Metric", style="cyan")
        summary_table.add_column("Value", style="yellow")
        
        summary_table.add_row("Total Tests", str(total_tests))
        summary_table.add_row("Successful", f"{successful_tests} ({successful_tests/total_tests:.1%})")
        summary_table.add_row("Average Time", f"{avg_time:.2f}s")
        summary_table.add_row("Average Quality", f"{avg_quality:.1%}")
        
        console.print(summary_table)
        
        # Detailed results table
        details_table = Table(title="Detailed Test Results")
        details_table.add_column("Test Name", style="cyan")
        details_table.add_column("Page Type", style="blue")
        details_table.add_column("Success", style="green")
        details_table.add_column("Time (s)", style="yellow")
        details_table.add_column("Quality", style="magenta")
        details_table.add_column("Missing Fields", style="red")
        
        for result in self.test_results:
            details_table.add_row(
                result.test_case.name,
                result.test_case.page_type.value,
                "✓" if result.success else "✗",
                f"{result.extraction_time:.2f}",
                f"{result.data_quality_score:.1%}",
                ", ".join(result.missing_fields[:3]) + ("..." if len(result.missing_fields) > 3 else "")
                if result.missing_fields else "None"
            )
        
        console.print(details_table)
        
        # Save results to JSON
        self.save_results()
    
    def save_results(self, filename: str = "steam_scraper_test_results.json") -> None:
        """Save test results to JSON file"""
        results_data = {
            "test_run": datetime.now().isoformat(),
            "summary": {
                "total_tests": len(self.test_results),
                "successful_tests": sum(1 for r in self.test_results if r.success),
                "average_extraction_time": sum(r.extraction_time for r in self.test_results) / len(self.test_results) if self.test_results else 0,
                "average_quality_score": sum(r.data_quality_score for r in self.test_results) / len(self.test_results) if self.test_results else 0
            },
            "detailed_results": [
                {
                    "test_name": r.test_case.name,
                    "url": r.test_case.url,
                    "page_type": r.test_case.page_type.value,
                    "success": r.success,
                    "extraction_time": r.extraction_time,
                    "quality_score": r.data_quality_score,
                    "missing_fields": r.missing_fields,
                    "error_message": r.error_message,
                    "extracted_data_sample": str(r.extracted_data)[:500] if r.extracted_data else None
                }
                for r in self.test_results
            ]
        }
        
        with open(filename, 'w') as f:
            json.dump(results_data, f, indent=2)
        
        console.print(f"\n[green]Results saved to {filename}[/green]")

def main():
    """Main execution function"""
    # Get API key from environment or prompt
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        console.print("[yellow]Please set FIRECRAWL_API_KEY environment variable[/yellow]")
        api_key = input("Enter your Firecrawl API key: ")
    
    # Initialize tester
    tester = SteamScraperTester(api_key)
    
    # Menu
    console.print("\n[bold cyan]Steam Scraper Test Suite[/bold cyan]")
    console.print("1. Run all tests")
    console.print("2. Test specific page")
    console.print("3. Compare extraction strategies")
    console.print("4. Run quick test (first 3 pages only)")
    
    choice = input("\nSelect option (1-4): ")
    
    if choice == "1":
        tester.run_all_tests()
        tester.generate_report()
    elif choice == "2":
        console.print("\nAvailable test cases:")
        for i, tc in enumerate(tester.test_cases):
            console.print(f"{i+1}. {tc.name} - {tc.description}")
        
        idx = int(input("\nSelect test case number: ")) - 1
        if 0 <= idx < len(tester.test_cases):
            result = tester.test_single_scrape(tester.test_cases[idx])
            tester.test_results = [result]
            tester.generate_report()
    elif choice == "3":
        console.print("\nAvailable test cases for comparison:")
        for tc in tester.test_cases[:5]:  # Show first 5 for strategy comparison
            console.print(f"- {tc.name}")
        
        name = input("\nEnter test case name: ")
        tester.run_strategy_comparison(name)
    elif choice == "4":
        # Quick test with first 3 cases
        tester.test_cases = tester.test_cases[:3]
        tester.run_all_tests()
        tester.generate_report()

if __name__ == "__main__":
    main()