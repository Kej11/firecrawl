"""
Limited test runner for comparing v1 and v2 Firecrawl features
Runs a subset of tests to avoid API limits and focus on comparison
"""

import os
import sys
import asyncio
import json
from datetime import datetime
from rich.console import Console

console = Console()

def run_v1_limited_tests():
    """Run limited v1 tests"""
    from steam_scraper_test import SteamScraperTester
    
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        console.print("[red]API key not found[/red]")
        return None
    
    tester = SteamScraperTester(api_key)
    
    # Limit to 3 key test cases
    tester.test_cases = tester.test_cases[:3]
    
    console.print("\n[bold cyan]Running V1 Tests (Limited)[/bold cyan]")
    
    for test_case in tester.test_cases:
        result = tester.test_single_scrape(test_case)
        tester.test_results.append(result)
    
    tester.save_results("v1_limited_results.json")
    return tester.test_results

async def run_v2_limited_tests():
    """Run limited v2 tests"""
    from steam_scraper_v2_test import FirecrawlV2Tester
    
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        console.print("[red]API key not found[/red]")
        return None
    
    tester = FirecrawlV2Tester(api_key)
    
    # Select key v2 tests that showcase new features
    selected_tests = [
        # Basic v2 scrape
        tester.test_cases[0],  # V2 Basic Game Scrape
        # Advanced JSON extraction
        tester.test_cases[1],  # V2 JSON Schema Extraction
        # Smart crawl (key v2 feature)
        tester.test_cases[2],  # Smart Crawl - Top Sellers
        # Extract endpoint (v2 exclusive)
        tester.test_cases[4],  # Extract Single Game
        # Summary format (v2 exclusive)
        tester.test_cases[8],  # Game Page Summary
    ]
    
    tester.test_cases = selected_tests
    
    console.print("\n[bold cyan]Running V2 Tests (Limited)[/bold cyan]")
    
    await tester.run_all_tests()
    tester.save_results("v2_limited_results.json")
    return tester.results

def compare_results(v1_results, v2_results):
    """Compare and analyze test results"""
    console.print("\n[bold magenta]Comparison Analysis[/bold magenta]\n")
    
    # Performance comparison
    v1_times = [r.extraction_time for r in v1_results if hasattr(r, 'extraction_time')]
    v2_times = [r.execution_time for r in v2_results if hasattr(r, 'execution_time')]
    
    v1_avg_time = sum(v1_times) / len(v1_times) if v1_times else 0
    v2_avg_time = sum(v2_times) / len(v2_times) if v2_times else 0
    
    console.print(f"[yellow]Average Extraction Time:[/yellow]")
    console.print(f"  V1: {v1_avg_time:.2f}s")
    console.print(f"  V2: {v2_avg_time:.2f}s")
    if v1_avg_time > 0:
        improvement = ((v1_avg_time - v2_avg_time) / v1_avg_time) * 100
        console.print(f"  Improvement: {improvement:.1f}%")
    
    # Success rate comparison
    v1_success = sum(1 for r in v1_results if r.success) / len(v1_results) if v1_results else 0
    v2_success = sum(1 for r in v2_results if r.success) / len(v2_results) if v2_results else 0
    
    console.print(f"\n[yellow]Success Rate:[/yellow]")
    console.print(f"  V1: {v1_success:.1%}")
    console.print(f"  V2: {v2_success:.1%}")
    
    # Data quality comparison
    v1_quality = [r.data_quality_score for r in v1_results if hasattr(r, 'data_quality_score')]
    v2_quality = []
    for r in v2_results:
        if hasattr(r, 'quality_metrics') and r.quality_metrics:
            # Get any quality metric available
            for key in ['json_completeness', 'format_completeness', 'has_data']:
                if key in r.quality_metrics:
                    v2_quality.append(r.quality_metrics[key])
                    break
    
    v1_avg_quality = sum(v1_quality) / len(v1_quality) if v1_quality else 0
    v2_avg_quality = sum(v2_quality) / len(v2_quality) if v2_quality else 0
    
    console.print(f"\n[yellow]Data Quality Score:[/yellow]")
    console.print(f"  V1: {v1_avg_quality:.1%}")
    console.print(f"  V2: {v2_avg_quality:.1%}")
    
    # Feature comparison
    console.print(f"\n[yellow]Feature Capabilities:[/yellow]")
    console.print(f"  V1: Basic scraping, JSON extraction")
    console.print(f"  V2: Smart crawling, Extract endpoint, Summary format, Enhanced caching")
    
    # V2-exclusive features demonstrated
    v2_features = set()
    for r in v2_results:
        if hasattr(r, 'test_case'):
            v2_features.add(r.test_case.test_type.value)
    
    console.print(f"\n[yellow]V2 Features Tested:[/yellow]")
    for feature in v2_features:
        console.print(f"  • {feature}")
    
    return {
        "performance": {
            "v1_avg_time": v1_avg_time,
            "v2_avg_time": v2_avg_time,
            "improvement": ((v1_avg_time - v2_avg_time) / v1_avg_time * 100) if v1_avg_time > 0 else 0
        },
        "success": {
            "v1": v1_success,
            "v2": v2_success
        },
        "quality": {
            "v1": v1_avg_quality,
            "v2": v2_avg_quality
        }
    }

def main():
    """Main execution"""
    from dotenv import load_dotenv
    load_dotenv()
    
    console.print("[bold green]Starting Limited Test Comparison[/bold green]")
    console.print("Running subset of tests to compare V1 vs V2 capabilities\n")
    
    # Run V1 tests
    v1_results = run_v1_limited_tests()
    
    if not v1_results:
        console.print("[red]V1 tests failed[/red]")
        return
    
    # Run V2 tests
    v2_results = asyncio.run(run_v2_limited_tests())
    
    if not v2_results:
        console.print("[red]V2 tests failed[/red]")
        return
    
    # Compare results
    comparison = compare_results(v1_results, v2_results)
    
    # Save comparison
    with open("comparison_results.json", "w") as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "comparison": comparison,
            "v1_tests_run": len(v1_results),
            "v2_tests_run": len(v2_results)
        }, f, indent=2)
    
    console.print("\n[green]Comparison complete! Results saved to comparison_results.json[/green]")

if __name__ == "__main__":
    main()