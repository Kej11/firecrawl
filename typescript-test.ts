import FirecrawlApp from '@mendable/firecrawl-js';
import { config } from 'dotenv';

config();

// TypeScript interfaces for type safety
interface GamePricing {
  current: string;
  original?: string;
  discount?: string;
  isFree?: boolean;
}

interface GameReviews {
  summary: string;
  percentage: string;
  totalCount: string;
  recent?: string;
}

interface SystemRequirements {
  minimum: string;
  recommended?: string;
}

interface GameData {
  title: string;
  appId: string;
  pricing: GamePricing;
  developer: string;
  publisher: string;
  releaseDate: string;
  description?: string;
  reviews: GameReviews;
  tags: string[];
  systemRequirements: SystemRequirements;
  features?: string[];
}

interface GameListItem {
  title: string;
  url: string;
  price: string;
  discount?: string;
  tags?: string[];
}

interface GameList {
  games: GameListItem[];
  totalResults?: string;
}

class TypeScriptFirecrawlTester {
  private app: FirecrawlApp;
  private results: Array<{
    method: string;
    duration: number;
    success: boolean;
    dataSize: number;
    fieldCount: number;
    error?: string;
  }> = [];

  constructor(apiKey: string) {
    this.app = new FirecrawlApp({ apiKey });
  }

  private async timeTest<T>(
    name: string, 
    testFunction: () => Promise<T>
  ): Promise<T | null> {
    console.log(`\n🔵 ${name}`);
    const start = performance.now();
    
    try {
      const result = await testFunction();
      const duration = (performance.now() - start) / 1000;
      const dataSize = JSON.stringify(result).length;
      const fieldCount = this.countFields(result);
      
      console.log(`✅ Success in ${duration.toFixed(2)}s - ${dataSize} bytes, ${fieldCount} fields`);
      
      this.results.push({
        method: name,
        duration,
        success: true,
        dataSize,
        fieldCount
      });
      
      return result;
    } catch (error) {
      const duration = (performance.now() - start) / 1000;
      console.log(`❌ Failed in ${duration.toFixed(2)}s: ${error.message}`);
      
      this.results.push({
        method: name,
        duration,
        success: false,
        dataSize: 0,
        fieldCount: 0,
        error: error.message
      });
      
      return null;
    }
  }

  private countFields(obj: any, count = 0): number {
    if (typeof obj !== 'object' || obj === null) return count;
    
    for (const key in obj) {
      count++;
      if (typeof obj[key] === 'object' && obj[key] !== null && !Array.isArray(obj[key])) {
        count = this.countFields(obj[key], count);
      }
    }
    return count;
  }

  async testBasicJSON(): Promise<any> {
    return await this.timeTest("TypeScript Basic JSON", async () => {
      const result = await this.app.scrape('https://store.steampowered.com/app/730/CounterStrike_2/', {
        formats: [{
          type: "json",
          prompt: "Extract game title, price, developer, and basic information"
        }]
      });
      
      console.log('Basic JSON Result:', JSON.stringify(result.json, null, 2));
      return result.json;
    });
  }

  async testTypedSchemaJSON(): Promise<GameData | null> {
    const gameSchema = {
      type: "object" as const,
      properties: {
        title: { 
          type: "string" as const,
          description: "Game title"
        },
        appId: { 
          type: "string" as const,
          description: "Steam App ID from URL"
        },
        pricing: {
          type: "object" as const,
          properties: {
            current: { type: "string" as const, description: "Current price" },
            original: { type: "string" as const, description: "Original price if discounted" },
            discount: { type: "string" as const, description: "Discount percentage" },
            isFree: { type: "boolean" as const, description: "Is the game free" }
          }
        },
        developer: { 
          type: "string" as const,
          description: "Game developer company"
        },
        publisher: { 
          type: "string" as const,
          description: "Game publisher company"
        },
        releaseDate: { 
          type: "string" as const,
          description: "Game release date"
        },
        description: { 
          type: "string" as const,
          description: "Game description/summary"
        },
        reviews: {
          type: "object" as const,
          properties: {
            summary: { type: "string" as const, description: "Review summary (e.g., Very Positive)" },
            percentage: { type: "string" as const, description: "Positive review percentage" },
            totalCount: { type: "string" as const, description: "Total number of reviews" },
            recent: { type: "string" as const, description: "Recent review trend" }
          }
        },
        tags: {
          type: "array" as const,
          items: { type: "string" as const },
          description: "Game tags/genres",
          maxItems: 10
        },
        systemRequirements: {
          type: "object" as const,
          properties: {
            minimum: { type: "string" as const, description: "Minimum system requirements" },
            recommended: { type: "string" as const, description: "Recommended system requirements" }
          }
        },
        features: {
          type: "array" as const,
          items: { type: "string" as const },
          description: "Game features (multiplayer, achievements, etc.)"
        }
      },
      required: ["title", "developer"]
    };

    return await this.timeTest("TypeScript Typed Schema JSON", async () => {
      const result = await this.app.scrape('https://store.steampowered.com/app/381210/Dead_by_Daylight/', {
        formats: [{
          type: "json",
          prompt: `Extract comprehensive game information from this Steam page including:
          - Game title and Steam App ID
          - Complete pricing information (current price, original price, discounts, free status)
          - Developer and publisher information
          - Release date and game description
          - Detailed review information (summary, percentage, count, recent trends)
          - Game tags and genres (up to 10)
          - System requirements (minimum and recommended)
          - Game features (multiplayer, achievements, trading cards, etc.)
          
          Be thorough and extract as much detail as possible.`,
          schema: gameSchema
        }]
      });
      
      console.log('Typed Schema Result:', JSON.stringify(result.json, null, 2));
      return result.json as GameData;
    });
  }

  async testTypedCrawl(): Promise<GameList | null> {
    const gameListSchema = {
      type: "object" as const,
      properties: {
        games: {
          type: "array" as const,
          items: {
            type: "object" as const,
            properties: {
              title: { type: "string" as const },
              url: { type: "string" as const },
              price: { type: "string" as const },
              discount: { type: "string" as const },
              tags: { type: "array" as const, items: { type: "string" as const } }
            }
          }
        },
        totalResults: { type: "string" as const }
      }
    };

    return await this.timeTest("TypeScript Typed Crawl", async () => {
      const result = await this.app.crawl('https://store.steampowered.com/search/?filter=topsellers', {
        limit: 1,
        scrapeOptions: {
          formats: [{
            type: "json",
            prompt: "Extract the first 10 games from this search results page with their titles, prices, URLs, and any discount information",
            schema: gameListSchema
          }]
        }
      });
      
      const gameList = result.data?.[0]?.json as GameList;
      console.log(`Crawl found ${gameList?.games?.length || 0} games`);
      return gameList;
    });
  }

  async testTypedExtract(): Promise<GameData | null> {
    const gameSchema = {
      type: "object" as const,
      properties: {
        title: { type: "string" as const },
        price: { type: "string" as const },
        developer: { type: "string" as const },
        publisher: { type: "string" as const },
        reviews: { type: "string" as const },
        releaseDate: { type: "string" as const },
        tags: { type: "array" as const, items: { type: "string" as const } }
      }
    };

    return await this.timeTest("TypeScript Typed Extract", async () => {
      const result = await this.app.extract({
        urls: ['https://store.steampowered.com/app/730/CounterStrike_2/'],
        prompt: "Extract comprehensive game information including title, price, developer, publisher, reviews, release date, and popular tags",
        schema: gameSchema
      });
      
      const extractedData = result.data as GameData;
      console.log('Extract Result:', JSON.stringify(extractedData, null, 2));
      return extractedData;
    });
  }

  async testMultipleFormats(): Promise<any> {
    return await this.timeTest("TypeScript Multiple Formats", async () => {
      const result = await this.app.scrape('https://store.steampowered.com/app/1203620/Enshrouded/', {
        formats: [
          "markdown",
          {
            type: "json",
            prompt: "Extract game title, price, early access status, and developer",
            schema: {
              type: "object" as const,
              properties: {
                title: { type: "string" as const },
                price: { type: "string" as const },
                isEarlyAccess: { type: "boolean" as const },
                developer: { type: "string" as const },
                earlyAccessDate: { type: "string" as const }
              }
            }
          }
        ]
      });
      
      return {
        json: result.json,
        markdownLength: result.markdown?.length || 0,
        hasMultipleFormats: !!(result.json && result.markdown)
      };
    });
  }

  generateTypeScriptReport(): void {
    console.log('\n' + '='.repeat(80));
    console.log('📊 TYPESCRIPT FIRECRAWL TEST RESULTS\n');

    const successful = this.results.filter(r => r.success).length;
    const total = this.results.length;
    console.log(`✅ Success Rate: ${successful}/${total} (${(successful/total*100).toFixed(1)}%)`);

    if (successful > 0) {
      const successfulTests = this.results.filter(r => r.success);
      const avgDuration = successfulTests.reduce((sum, r) => sum + r.duration, 0) / successfulTests.length;
      const avgDataSize = successfulTests.reduce((sum, r) => sum + r.dataSize, 0) / successfulTests.length;
      
      console.log(`⏱️  Average Duration: ${avgDuration.toFixed(2)}s`);
      console.log(`📦 Average Data Size: ${(avgDataSize/1024).toFixed(1)}KB`);
    }

    console.log('\n🏃 TypeScript Performance Rankings:');
    this.results
      .filter(r => r.success)
      .sort((a, b) => a.duration - b.duration)
      .forEach((test, i) => {
        console.log(`  ${i + 1}. ${test.method}: ${test.duration.toFixed(2)}s (${test.fieldCount} fields)`);
      });

    console.log('\n💡 TypeScript Recommendations:');
    console.log('  • Strong typing improves development experience');
    console.log('  • Schema validation ensures data consistency');
    console.log('  • Type inference works well with JSON responses');
    console.log('  • Error handling benefits from TypeScript types');
  }

  async runAllTests(): Promise<void> {
    console.log('🚀 TypeScript Firecrawl v3.0.3 Test Suite\n');

    await this.testBasicJSON();
    await this.sleep(3000);

    await this.testTypedSchemaJSON();
    await this.sleep(3000);

    await this.testTypedCrawl();
    await this.sleep(3000);

    await this.testMultipleFormats();
    await this.sleep(3000);

    // Extract test (expect this to be slow)
    await this.testTypedExtract();

    this.generateTypeScriptReport();
  }

  private sleep(ms: number): Promise<void> {
    return new Promise(resolve => setTimeout(resolve, ms));
  }
}

// Production TypeScript Steam Scraper Class
export class ProductionSteamScraperTS {
  private app: FirecrawlApp;

  constructor(apiKey: string) {
    this.app = new FirecrawlApp({ apiKey });
  }

  async quickGameInfo(url: string): Promise<{ title: string; price: string; developer: string; reviews: string } | null> {
    try {
      const result = await this.app.scrape(url, {
        formats: [{
          type: "json",
          prompt: "Extract game title, price, developer, and review summary"
        }]
      });
      
      return result.json as { title: string; price: string; developer: string; reviews: string };
    } catch (error) {
      console.error('Quick game info failed:', error);
      return null;
    }
  }

  async fullGameData(url: string): Promise<GameData | null> {
    const schema = {
      type: "object" as const,
      properties: {
        title: { type: "string" as const },
        appId: { type: "string" as const },
        pricing: {
          type: "object" as const,
          properties: {
            current: { type: "string" as const },
            original: { type: "string" as const },
            discount: { type: "string" as const }
          }
        },
        developer: { type: "string" as const },
        publisher: { type: "string" as const },
        reviews: {
          type: "object" as const,
          properties: {
            summary: { type: "string" as const },
            percentage: { type: "string" as const },
            totalCount: { type: "string" as const }
          }
        },
        tags: { type: "array" as const, items: { type: "string" as const } }
      }
    };

    try {
      const result = await this.app.scrape(url, {
        formats: [{
          type: "json",
          prompt: "Extract comprehensive game information",
          schema
        }]
      });
      
      return result.json as GameData;
    } catch (error) {
      console.error('Full game data failed:', error);
      return null;
    }
  }

  async searchGames(searchUrl: string): Promise<GameList | null> {
    const schema = {
      type: "object" as const,
      properties: {
        games: {
          type: "array" as const,
          items: {
            type: "object" as const,
            properties: {
              title: { type: "string" as const },
              url: { type: "string" as const },
              price: { type: "string" as const },
              discount: { type: "string" as const }
            }
          }
        }
      }
    };

    try {
      const result = await this.app.crawl(searchUrl, {
        limit: 1,
        scrapeOptions: {
          formats: [{ type: "json", prompt: "Extract games list", schema }]
        }
      });
      
      return result.data?.[0]?.json as GameList;
    } catch (error) {
      console.error('Search games failed:', error);
      return null;
    }
  }
}

// Run the tests
const tester = new TypeScriptFirecrawlTester(process.env.FIRECRAWL_API_KEY!);
tester.runAllTests();