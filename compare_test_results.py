"""
Comparison tool for v1 vs v2 test results
Analyzes and compares performance, quality, and features
"""

import json
import os
from typing import Dict, List, Any
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.columns import Columns
from rich import box

console = Console()

class TestResultsComparator:
    """Compare v1 and v2 test results"""
    
    def __init__(self, v1_file: str = "steam_scraper_test_results.json", 
                 v2_file: str = "steam_v2_test_results.json"):
        """Initialize with result files"""
        self.v1_results = self._load_results(v1_file) if os.path.exists(v1_file) else None
        self.v2_results = self._load_results(v2_file) if os.path.exists(v2_file) else None
    
    def _load_results(self, filename: str) -> Dict:
        """Load results from JSON file"""
        try:
            with open(filename, 'r') as f:
                return json.load(f)
        except Exception as e:
            console.print(f"[red]Error loading {filename}: {e}[/red]")
            return None
    
    def compare_performance(self):
        """Compare performance metrics between v1 and v2"""
        if not self.v1_results or not self.v2_results:
            console.print("[red]Missing test results for comparison[/red]")
            return
        
        # Create comparison table
        table = Table(title="Performance Comparison: V1 vs V2", box=box.ROUNDED)
        table.add_column("Metric", style="cyan", no_wrap=True)
        table.add_column("V1", justify="center", style="yellow")
        table.add_column("V2", justify="center", style="green")
        table.add_column("Improvement", justify="center", style="magenta")
        
        # Extract metrics
        v1_summary = self.v1_results.get("summary", {})
        v2_summary = self.v2_results.get("summary", {})
        
        # Success rate
        v1_success_rate = v1_summary.get("successful_tests", 0) / v1_summary.get("total_tests", 1)
        v2_success_rate = v2_summary.get("successful", 0) / v2_summary.get("total_tests", 1)
        
        table.add_row(
            "Success Rate",
            f"{v1_success_rate:.1%}",
            f"{v2_success_rate:.1%}",
            f"{(v2_success_rate - v1_success_rate)*100:+.1f}%"
        )
        
        # Average time
        v1_avg_time = v1_summary.get("average_extraction_time", 0)
        v2_avg_time = self._calculate_v2_avg_time()
        
        table.add_row(
            "Avg Extraction Time",
            f"{v1_avg_time:.2f}s",
            f"{v2_avg_time:.2f}s",
            f"{((v1_avg_time - v2_avg_time) / v1_avg_time * 100):+.1f}% faster" if v1_avg_time > 0 else "N/A"
        )
        
        # Quality score
        v1_quality = v1_summary.get("average_quality_score", 0)
        v2_quality = self._calculate_v2_avg_quality()
        
        table.add_row(
            "Avg Quality Score",
            f"{v1_quality:.1%}",
            f"{v2_quality:.1%}",
            f"{(v2_quality - v1_quality)*100:+.1f}%"
        )
        
        console.print(table)
    
    def compare_features(self):
        """Compare feature capabilities"""
        table = Table(title="Feature Comparison", box=box.ROUNDED)
        table.add_column("Feature", style="cyan")
        table.add_column("V1 Support", justify="center")
        table.add_column("V2 Support", justify="center")
        table.add_column("Notes", style="dim")
        
        features = [
            ("Basic Scraping", "✓", "✓", "Both support basic scraping"),
            ("JSON Schema Extraction", "✓", "✓", "V2 has improved format"),
            ("Smart Crawling", "✗", "✓", "V2 adds natural language prompts"),
            ("Extract Endpoint", "Limited", "✓", "V2 has dedicated endpoint"),
            ("Batch Operations", "✗", "✓", "V2 supports batch scraping"),
            ("Summary Format", "✗", "✓", "V2 adds AI summaries"),
            ("Screenshot", "Basic", "Enhanced", "V2 has better controls"),
            ("Caching", "Manual", "Default", "V2 has built-in caching"),
            ("Web Search", "✗", "✓", "V2 can enhance with search"),
            ("Async Operations", "Limited", "Full", "V2 has better async support")
        ]
        
        for feature, v1, v2, notes in features:
            v1_styled = f"[green]{v1}[/green]" if v1 == "✓" else f"[red]{v1}[/red]" if v1 == "✗" else f"[yellow]{v1}[/yellow]"
            v2_styled = f"[green]{v2}[/green]" if v2 == "✓" else f"[red]{v2}[/red]" if v2 == "✗" else f"[yellow]{v2}[/yellow]"
            table.add_row(feature, v1_styled, v2_styled, notes)
        
        console.print(table)
    
    def show_v2_exclusive_features(self):
        """Show features only available in v2"""
        if not self.v2_results:
            console.print("[red]V2 results not available[/red]")
            return
        
        panel_content = """
[bold cyan]V2 Exclusive Features:[/bold cyan]

[yellow]1. Smart Crawling[/yellow]
   • Natural language prompts for crawl guidance
   • Automatic link discovery and filtering
   • Context-aware page selection

[yellow]2. Extract Endpoint[/yellow]
   • Domain-wide extraction with patterns
   • Prompt-based extraction without schemas
   • Web search enhancement

[yellow]3. Enhanced Formats[/yellow]
   • Summary format for quick insights
   • Improved screenshot options
   • Better JSON extraction

[yellow]4. Performance[/yellow]
   • Default caching (2 days)
   • Batch operations
   • Async job handling

[yellow]5. Quality of Life[/yellow]
   • Sensible defaults (blockAds, etc.)
   • Simplified API surface
   • Better error handling
        """
        
        console.print(Panel(panel_content, title="V2 Advantages", border_style="green"))
    
    def generate_migration_recommendations(self):
        """Generate recommendations for migrating from v1 to v2"""
        recommendations = []
        
        if self.v1_results and self.v2_results:
            # Analyze test patterns
            v2_test_types = set()
            if "results" in self.v2_results:
                for result in self.v2_results["results"]:
                    v2_test_types.add(result.get("type", ""))
            
            if "SMART_CRAWL" in str(v2_test_types):
                recommendations.append("Use smart crawling for complex multi-page extraction")
            
            if "EXTRACT" in str(v2_test_types):
                recommendations.append("Migrate bulk operations to Extract endpoint")
            
            recommendations.append("Enable default caching with maxAge parameter")
            recommendations.append("Use batch scraping for multiple URLs")
            recommendations.append("Leverage natural language prompts for flexibility")
        
        panel_content = "[bold cyan]Migration Recommendations:[/bold cyan]\n\n"
        for i, rec in enumerate(recommendations, 1):
            panel_content += f"{i}. {rec}\n"
        
        console.print(Panel(panel_content, title="V1 → V2 Migration Guide", border_style="yellow"))
    
    def _calculate_v2_avg_time(self) -> float:
        """Calculate average time for v2 tests"""
        if not self.v2_results or "results" not in self.v2_results:
            return 0.0
        
        times = [r.get("execution_time", 0) for r in self.v2_results["results"]]
        return sum(times) / len(times) if times else 0.0
    
    def _calculate_v2_avg_quality(self) -> float:
        """Calculate average quality for v2 tests"""
        if not self.v2_results or "results" not in self.v2_results:
            return 0.0
        
        quality_scores = []
        for result in self.v2_results["results"]:
            metrics = result.get("quality_metrics", {})
            # Get any quality-related metric
            for key in ["json_completeness", "format_completeness", "has_data"]:
                if key in metrics:
                    quality_scores.append(metrics[key])
                    break
        
        return sum(quality_scores) / len(quality_scores) if quality_scores else 0.0
    
    def run_full_comparison(self):
        """Run complete comparison analysis"""
        console.print(Panel.fit(
            "[bold cyan]Firecrawl V1 vs V2 Comparison Analysis[/bold cyan]",
            border_style="cyan"
        ))
        
        console.print("\n")
        self.compare_performance()
        
        console.print("\n")
        self.compare_features()
        
        console.print("\n")
        self.show_v2_exclusive_features()
        
        console.print("\n")
        self.generate_migration_recommendations()
        
        # Summary
        console.print("\n")
        console.print(Panel(
            "[bold green]Summary:[/bold green]\n\n"
            "V2 offers significant improvements in:\n"
            "• Feature richness (smart crawling, extract endpoint)\n"
            "• Performance (built-in caching, batch operations)\n"
            "• Developer experience (better defaults, simpler API)\n\n"
            "[yellow]Recommendation:[/yellow] Migrate to V2 for production use",
            title="Conclusion",
            border_style="green"
        ))

def main():
    """Main execution"""
    comparator = TestResultsComparator()
    
    console.print("\n[bold cyan]Test Results Comparison Tool[/bold cyan]")
    console.print("1. Full comparison analysis")
    console.print("2. Performance comparison only")
    console.print("3. Feature comparison only")
    console.print("4. V2 exclusive features")
    console.print("5. Migration recommendations")
    
    choice = input("\nSelect option (1-5): ")
    
    if choice == "1":
        comparator.run_full_comparison()
    elif choice == "2":
        comparator.compare_performance()
    elif choice == "3":
        comparator.compare_features()
    elif choice == "4":
        comparator.show_v2_exclusive_features()
    elif choice == "5":
        comparator.generate_migration_recommendations()

if __name__ == "__main__":
    main()