import os
import time
import json
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass
from firecrawl import Firecrawl
from dotenv import load_dotenv

load_dotenv()

@dataclass
class GamePricing:
    current: str
    original: Optional[str] = None
    discount: Optional[str] = None
    is_free: Optional[bool] = None

@dataclass
class GameReviews:
    summary: str
    percentage: str
    total_count: str
    recent: Optional[str] = None

@dataclass
class SystemRequirements:
    minimum: str
    recommended: Optional[str] = None

@dataclass
class GameData:
    title: str
    app_id: str
    pricing: GamePricing
    developer: str
    publisher: str
    release_date: str
    reviews: GameReviews
    tags: List[str]
    system_requirements: SystemRequirements
    description: Optional[str] = None
    features: Optional[List[str]] = None

@dataclass
class GameListItem:
    title: str
    url: str
    price: str
    discount: Optional[str] = None
    tags: Optional[List[str]] = None

@dataclass
class GameList:
    games: List[GameListItem]
    total_results: Optional[str] = None

class PythonFirecrawlTester:
    def __init__(self, api_key: str):
        self.app = Firecrawl(api_key=api_key)
        self.results = []
    
    def time_test(self, name: str, test_function):
        print(f"\n🔵 {name}")
        start = time.time()
        
        try:
            result = test_function()
            duration = time.time() - start
            data_size = len(json.dumps(result))
            field_count = self.count_fields(result)
            
            print(f"✅ Success in {duration:.2f}s - {data_size} bytes, {field_count} fields")
            
            self.results.append({
                "method": name,
                "duration": duration,
                "success": True,
                "data_size": data_size,
                "field_count": field_count
            })
            
            return result
        except Exception as error:
            duration = time.time() - start
            print(f"❌ Failed in {duration:.2f}s: {str(error)}")
            
            self.results.append({
                "method": name,
                "duration": duration,
                "success": False,
                "data_size": 0,
                "field_count": 0,
                "error": str(error)
            })
            
            return None
    
    def count_fields(self, obj, count=0):
        if not isinstance(obj, dict):
            return count
        
        for key, value in obj.items():
            count += 1
            if isinstance(value, dict):
                count = self.count_fields(value, count)
        
        return count
    
    def test_basic_scrape(self):
        def test():
            result = self.app.scrape(
                'https://store.steampowered.com/app/730/CounterStrike_2/',
                formats=[{
                    'type': 'json',
                    'prompt': 'Extract game title, price, developer, and basic information'
                }]
            )
            print('Python Basic Scrape Result:', json.dumps(result['json'], indent=2))
            return result['json']
        
        return self.time_test("Python Basic Scrape", test)
    
    def test_schema_scrape(self):
        game_schema = {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Game title"},
                "appId": {"type": "string", "description": "Steam App ID from URL"},
                "pricing": {
                    "type": "object",
                    "properties": {
                        "current": {"type": "string", "description": "Current price"},
                        "original": {"type": "string", "description": "Original price if discounted"},
                        "discount": {"type": "string", "description": "Discount percentage"},
                        "isFree": {"type": "boolean", "description": "Is the game free"}
                    }
                },
                "developer": {"type": "string", "description": "Game developer company"},
                "publisher": {"type": "string", "description": "Game publisher company"},
                "releaseDate": {"type": "string", "description": "Game release date"},
                "reviews": {
                    "type": "object",
                    "properties": {
                        "summary": {"type": "string", "description": "Review summary"},
                        "percentage": {"type": "string", "description": "Positive review percentage"},
                        "totalCount": {"type": "string", "description": "Total number of reviews"}
                    }
                },
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Game tags/genres"
                },
                "systemRequirements": {
                    "type": "object",
                    "properties": {
                        "minimum": {"type": "string", "description": "Minimum system requirements"},
                        "recommended": {"type": "string", "description": "Recommended system requirements"}
                    }
                }
            },
            "required": ["title", "developer"]
        }
        
        def test():
            result = self.app.scrape(
                'https://store.steampowered.com/app/381210/Dead_by_Daylight/',
                formats=[{
                    'type': 'json',
                    'prompt': '''Extract comprehensive game information from this Steam page including:
                    - Game title and Steam App ID
                    - Complete pricing information (current price, original price, discounts, free status)
                    - Developer and publisher information
                    - Release date
                    - Detailed review information (summary, percentage, count)
                    - Game tags and genres
                    - System requirements (minimum and recommended)
                    
                    Be thorough and extract as much detail as possible.''',
                    'schema': game_schema
                }]
            )
            print('Python Schema Result:', json.dumps(result['json'], indent=2))
            return result['json']
        
        return self.time_test("Python Schema Scrape", test)
    
    def test_extract_method(self):
        game_schema = {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "price": {"type": "string"},
                "developer": {"type": "string"},
                "publisher": {"type": "string"},
                "reviews": {"type": "string"},
                "releaseDate": {"type": "string"},
                "tags": {"type": "array", "items": {"type": "string"}}
            }
        }
        
        def test():
            result = self.app.extract(
                urls=['https://store.steampowered.com/app/730/CounterStrike_2/'],
                prompt="Extract comprehensive game information including title, price, developer, publisher, reviews, release date, and popular tags",
                schema=game_schema
            )
            print('Python Extract Result:', json.dumps(result['data'], indent=2))
            return result['data']
        
        return self.time_test("Python Extract Method", test)
    
    def test_crawl_method(self):
        game_list_schema = {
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
                "totalResults": {"type": "string"}
            }
        }
        
        def test():
            result = self.app.crawl(
                'https://store.steampowered.com/search/?filter=topsellers',
                limit=1,
                scrape_options={
                    'formats': [{
                        'type': 'json',
                        'prompt': 'Extract the first 10 games from this search results page with their titles, prices, URLs, and any discount information',
                        'schema': game_list_schema
                    }]
                }
            )
            
            game_list = result['data'][0]['json'] if result.get('data') else None
            if game_list and game_list.get('games'):
                print(f"Python Crawl found {len(game_list['games'])} games")
            return game_list
        
        return self.time_test("Python Crawl Method", test)
    
    def test_multiple_formats(self):
        def test():
            result = self.app.scrape(
                'https://store.steampowered.com/app/1203620/Enshrouded/',
                formats=[
                    'markdown',
                    {
                        'type': 'json',
                        'prompt': 'Extract game title, price, early access status, and developer',
                        'schema': {
                            "type": "object",
                            "properties": {
                                "title": {"type": "string"},
                                "price": {"type": "string"},
                                "isEarlyAccess": {"type": "boolean"},
                                "developer": {"type": "string"},
                                "earlyAccessDate": {"type": "string"}
                            }
                        }
                    }
                ]
            )
            
            return {
                'json': result.get('json'),
                'markdown_length': len(result.get('markdown', '')),
                'has_multiple_formats': bool(result.get('json') and result.get('markdown'))
            }
        
        return self.time_test("Python Multiple Formats", test)
    
    def generate_python_report(self):
        print('\n' + '=' * 80)
        print('📊 PYTHON FIRECRAWL TEST RESULTS\n')

        successful = len([r for r in self.results if r['success']])
        total = len(self.results)
        print(f"✅ Success Rate: {successful}/{total} ({successful/total*100:.1f}%)")

        if successful > 0:
            successful_tests = [r for r in self.results if r['success']]
            avg_duration = sum(r['duration'] for r in successful_tests) / len(successful_tests)
            avg_data_size = sum(r['data_size'] for r in successful_tests) / len(successful_tests)
            
            print(f"⏱️  Average Duration: {avg_duration:.2f}s")
            print(f"📦 Average Data Size: {avg_data_size/1024:.1f}KB")

        print('\n🏃 Python Performance Rankings:')
        successful_sorted = sorted([r for r in self.results if r['success']], key=lambda x: x['duration'])
        for i, test in enumerate(successful_sorted):
            print(f"  {i + 1}. {test['method']}: {test['duration']:.2f}s ({test['field_count']} fields)")

        print('\n💡 Python Recommendations:')
        print('  • Type hints improve code reliability')
        print('  • Dataclasses provide clean data structures')
        print('  • Error handling is straightforward')
        print('  • Good integration with data analysis tools')
    
    def run_all_tests(self):
        print('🚀 Python Firecrawl v3 Test Suite\n')
        
        self.test_basic_scrape()
        time.sleep(3)
        
        self.test_schema_scrape()
        time.sleep(3)
        
        self.test_crawl_method()
        time.sleep(3)
        
        self.test_multiple_formats()
        time.sleep(3)
        
        # Extract test (expect this to be slow)
        self.test_extract_method()
        
        self.generate_python_report()

class ProductionSteamScraperPython:
    """Production-ready Python Steam scraper with type hints"""
    
    def __init__(self, api_key: str):
        self.app = Firecrawl(api_key=api_key)
    
    def quick_game_info(self, url: str) -> Optional[Dict[str, str]]:
        """Quick game info for real-time queries"""
        try:
            result = self.app.scrape(url, formats=[{
                'type': 'json',
                'prompt': 'Extract game title, price, developer, and review summary'
            }])
            return result['json']
        except Exception as e:
            print(f"Quick game info failed: {e}")
            return None
    
    def full_game_data(self, url: str) -> Optional[Dict[str, Any]]:
        """Comprehensive game data for database storage"""
        schema = {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "appId": {"type": "string"},
                "pricing": {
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
                        "totalCount": {"type": "string"}
                    }
                },
                "tags": {"type": "array", "items": {"type": "string"}}
            }
        }
        
        try:
            result = self.app.scrape(url, formats=[{
                'type': 'json',
                'prompt': 'Extract comprehensive game information',
                'schema': schema
            }])
            return result['json']
        except Exception as e:
            print(f"Full game data failed: {e}")
            return None
    
    def search_games(self, search_url: str) -> Optional[Dict[str, Any]]:
        """Extract games from search results"""
        schema = {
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
                }
            }
        }
        
        try:
            result = self.app.crawl(search_url, 
                limit=1,
                scrape_options={
                    'formats': [{'type': 'json', 'prompt': 'Extract games list', 'schema': schema}]
                }
            )
            return result['data'][0]['json']
        except Exception as e:
            print(f"Search games failed: {e}")
            return None

if __name__ == "__main__":
    tester = PythonFirecrawlTester(os.getenv('FIRECRAWL_API_KEY'))
    tester.run_all_tests()