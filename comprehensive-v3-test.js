import FirecrawlApp from '@mendable/firecrawl-js';
import dotenv from 'dotenv';

dotenv.config();

const app = new FirecrawlApp({ apiKey: process.env.FIRECRAWL_API_KEY });

// Steam URLs for testing
const TEST_URLS = {
    freeGame: 'https://store.steampowered.com/app/730/CounterStrike_2/',
    paidGame: 'https://store.steampowered.com/app/381210/Dead_by_Daylight/',
    earlyAccess: 'https://store.steampowered.com/app/1203620/Enshrouded/',
    searchPage: 'https://store.steampowered.com/search/?filter=topsellers',
    franchise: 'https://store.steampowered.com/franchise/CallofDuty'
};

// Define comprehensive schemas
const SCHEMAS = {
    gameDetail: {
        type: "object",
        properties: {
            title: { type: "string" },
            appId: { type: "string" },
            price: {
                type: "object",
                properties: {
                    current: { type: "string" },
                    original: { type: "string" },
                    discount: { type: "string" }
                }
            },
            developer: { type: "string" },
            publisher: { type: "string" },
            releaseDate: { type: "string" },
            description: { type: "string" },
            reviews: {
                type: "object",
                properties: {
                    summary: { type: "string" },
                    percentage: { type: "string" },
                    totalCount: { type: "string" }
                }
            },
            tags: { type: "array", items: { type: "string" } },
            systemRequirements: {
                type: "object",
                properties: {
                    minimum: { type: "string" },
                    recommended: { type: "string" }
                }
            },
            categories: { type: "array", items: { type: "string" } },
            screenshots: { type: "array", items: { type: "string" } }
        }
    },
    
    gameList: {
        type: "object",
        properties: {
            games: {
                type: "array",
                items: {
                    type: "object",
                    properties: {
                        title: { type: "string" },
                        url: { type: "string" },
                        price: { type: "string" },
                        discount: { type: "string" },
                        tags: { type: "array", items: { type: "string" } }
                    }
                }
            },
            totalResults: { type: "string" }
        }
    }
};

class V3TestRunner {
    constructor() {
        this.results = [];
    }

    async timeTest(name, testFunction) {
        console.log(`\n🔵 ${name}`);
        const start = performance.now();
        
        try {
            const result = await testFunction();
            const duration = (performance.now() - start) / 1000;
            
            const success = result && Object.keys(result).length > 0;
            const dataSize = JSON.stringify(result).length;
            
            console.log(`✅ Success in ${duration.toFixed(2)}s - ${dataSize} bytes`);
            
            this.results.push({
                name,
                success: true,
                duration,
                dataSize,
                result
            });
            
            return result;
        } catch (error) {
            const duration = (performance.now() - start) / 1000;
            console.log(`❌ Failed in ${duration.toFixed(2)}s: ${error.message}`);
            
            this.results.push({
                name,
                success: false,
                duration,
                dataSize: 0,
                error: error.message
            });
            
            return null;
        }
    }

    // Test 1: Basic v2 JSON extraction
    async testBasicJSON() {
        return await this.timeTest("Basic JSON Extraction (v2 format)", async () => {
            return await app.scrape(TEST_URLS.freeGame, {
                formats: [{
                    type: "json",
                    prompt: "Extract game title, price, developer, and basic information"
                }]
            });
        });
    }

    // Test 2: JSON with comprehensive schema
    async testSchemaJSON() {
        return await this.timeTest("JSON with Comprehensive Schema", async () => {
            return await app.scrape(TEST_URLS.paidGame, {
                formats: [{
                    type: "json",
                    prompt: `Extract comprehensive game information including:
                    - Title and Steam App ID
                    - Pricing (current, original, discount)
                    - Developer and publisher
                    - Release date and description
                    - Review summary, percentage, and count
                    - Game tags and categories
                    - System requirements (minimum and recommended)
                    - Screenshot URLs`,
                    schema: SCHEMAS.gameDetail
                }]
            });
        });
    }

    // Test 3: Multiple formats (JSON + Markdown)
    async testMultipleFormats() {
        return await this.timeTest("JSON + Markdown Combined", async () => {
            return await app.scrape(TEST_URLS.earlyAccess, {
                formats: [
                    "markdown",
                    {
                        type: "json",
                        prompt: "Extract game title, price, early access status, and developer",
                        schema: {
                            type: "object",
                            properties: {
                                title: { type: "string" },
                                price: { type: "string" },
                                isEarlyAccess: { type: "boolean" },
                                developer: { type: "string" },
                                earlyAccessDate: { type: "string" }
                            }
                        }
                    }
                ]
            });
        });
    }

    // Test 4: Game list extraction
    async testGameList() {
        return await this.timeTest("Game List Extraction", async () => {
            return await app.scrape(TEST_URLS.searchPage, {
                formats: [{
                    type: "json",
                    prompt: "Extract the first 10 games from this search results page with their titles, prices, and URLs",
                    schema: SCHEMAS.gameList
                }]
            });
        });
    }

    // Test 5: Summary format (new v2 feature)
    async testSummaryFormat() {
        return await this.timeTest("Summary Format", async () => {
            return await app.scrape(TEST_URLS.freeGame, {
                formats: ["summary"]
            });
        });
    }

    // Test 6: Extract format (different from JSON)
    async testExtractFormat() {
        return await this.timeTest("Extract Format", async () => {
            return await app.scrape(TEST_URLS.paidGame, {
                formats: ["extract"],
                extract: {
                    prompt: "Extract game information focusing on pricing, reviews, and gameplay features"
                }
            });
        });
    }

    // Test 7: JSON vs Extract comparison
    async testJSONvsExtract() {
        console.log(`\n🆚 JSON vs Extract Format Comparison`);
        
        const jsonResult = await this.timeTest("JSON Format (Structured)", async () => {
            return await app.scrape(TEST_URLS.freeGame, {
                formats: [{
                    type: "json",
                    prompt: "Extract game title, price, developer, and reviews",
                    schema: {
                        type: "object",
                        properties: {
                            title: { type: "string" },
                            price: { type: "string" },
                            developer: { type: "string" },
                            reviews: { type: "string" }
                        }
                    }
                }]
            });
        });

        const extractResult = await this.timeTest("Extract Format (Flexible)", async () => {
            return await app.scrape(TEST_URLS.freeGame, {
                formats: ["extract"],
                extract: {
                    prompt: "Extract game title, price, developer, and reviews"
                }
            });
        });

        // Compare outputs
        if (jsonResult && extractResult) {
            console.log("\n📊 Format Comparison:");
            console.log("JSON structure:", Object.keys(jsonResult.json || {}));
            console.log("Extract structure:", Object.keys(extractResult.extract || {}));
        }
    }

    // Test 8: Crawl with JSON extraction
    async testCrawlWithJSON() {
        return await this.timeTest("Crawl with JSON Extraction", async () => {
            return await app.crawl(TEST_URLS.searchPage, {
                limit: 3,
                scrapeOptions: {
                    formats: [{
                        type: "json",
                        prompt: "Extract game title and price from each page"
                    }]
                }
            });
        });
    }

    // Test 9: Performance stress test
    async testPerformanceStress() {
        console.log(`\n⚡ Performance Stress Test - 5 rapid requests`);
        
        const promises = [];
        for (let i = 0; i < 5; i++) {
            promises.push(
                this.timeTest(`Rapid Request ${i + 1}`, async () => {
                    return await app.scrape(TEST_URLS.freeGame, {
                        formats: [{
                            type: "json",
                            prompt: "Extract title and price quickly"
                        }]
                    });
                })
            );
        }
        
        await Promise.all(promises);
    }

    // Generate comprehensive report
    generateReport() {
        console.log('\n' + '='.repeat(80));
        console.log('📊 COMPREHENSIVE V3 TEST RESULTS\n');

        // Success rate
        const successful = this.results.filter(r => r.success).length;
        const total = this.results.length;
        console.log(`✅ Success Rate: ${successful}/${total} (${(successful/total*100).toFixed(1)}%)`);

        // Performance metrics
        const successfulTests = this.results.filter(r => r.success);
        if (successfulTests.length > 0) {
            const avgDuration = successfulTests.reduce((sum, r) => sum + r.duration, 0) / successfulTests.length;
            const avgDataSize = successfulTests.reduce((sum, r) => sum + r.dataSize, 0) / successfulTests.length;
            
            console.log(`⏱️  Average Duration: ${avgDuration.toFixed(2)}s`);
            console.log(`📦 Average Data Size: ${(avgDataSize/1024).toFixed(1)}KB`);
        }

        // Feature analysis
        console.log('\n🎯 Feature Analysis:');
        const featureResults = {};
        
        this.results.forEach(result => {
            const category = this.categorizeTest(result.name);
            if (!featureResults[category]) {
                featureResults[category] = { success: 0, total: 0 };
            }
            featureResults[category].total++;
            if (result.success) featureResults[category].success++;
        });

        Object.entries(featureResults).forEach(([category, stats]) => {
            const rate = (stats.success / stats.total * 100).toFixed(0);
            console.log(`  ${category}: ${stats.success}/${stats.total} (${rate}%)`);
        });

        // Speed rankings
        console.log('\n🏃 Speed Rankings (fastest to slowest):');
        const speedRanking = successfulTests
            .sort((a, b) => a.duration - b.duration)
            .slice(0, 5);
        
        speedRanking.forEach((test, i) => {
            console.log(`  ${i + 1}. ${test.name}: ${test.duration.toFixed(2)}s`);
        });

        // Data quality insights
        console.log('\n📋 Data Quality Insights:');
        const jsonTests = this.results.filter(r => r.success && r.name.includes('JSON'));
        const extractTests = this.results.filter(r => r.success && r.name.includes('Extract'));
        
        if (jsonTests.length > 0) {
            const avgJsonSize = jsonTests.reduce((sum, r) => sum + r.dataSize, 0) / jsonTests.length;
            console.log(`  JSON Format: Avg ${(avgJsonSize/1024).toFixed(1)}KB per response`);
        }
        
        if (extractTests.length > 0) {
            const avgExtractSize = extractTests.reduce((sum, r) => sum + r.dataSize, 0) / extractTests.length;
            console.log(`  Extract Format: Avg ${(avgExtractSize/1024).toFixed(1)}KB per response`);
        }

        // Recommendations
        console.log('\n💡 Recommendations for Steam Scraping:');
        this.generateRecommendations();

        // Save detailed results
        this.saveResults();
    }

    categorizeTest(testName) {
        if (testName.includes('JSON')) return 'JSON Extraction';
        if (testName.includes('Extract')) return 'Extract Format';
        if (testName.includes('Crawl')) return 'Multi-page Crawling';
        if (testName.includes('Summary')) return 'AI Summary';
        if (testName.includes('Multiple')) return 'Combined Formats';
        if (testName.includes('Rapid')) return 'Performance';
        return 'Other';
    }

    generateRecommendations() {
        const fastestJSON = this.results
            .filter(r => r.success && r.name.includes('JSON'))
            .sort((a, b) => a.duration - b.duration)[0];

        const fastestOverall = this.results
            .filter(r => r.success)
            .sort((a, b) => a.duration - b.duration)[0];

        if (fastestJSON) {
            console.log(`  • Fastest JSON method: ${fastestJSON.name} (${fastestJSON.duration.toFixed(2)}s)`);
        }
        
        if (fastestOverall) {
            console.log(`  • Fastest overall: ${fastestOverall.name} (${fastestOverall.duration.toFixed(2)}s)`);
        }

        console.log('  • Use JSON format for structured data (works in v3!)')
        console.log('  • Use Extract format for flexible AI-driven extraction');
        console.log('  • Combine formats for comprehensive data + speed');
        console.log('  • Summary format excellent for quick insights');
    }

    saveResults() {
        const reportData = {
            timestamp: new Date().toISOString(),
            sdk_version: "3.0.3",
            summary: {
                total_tests: this.results.length,
                successful: this.results.filter(r => r.success).length,
                avg_duration: this.results.filter(r => r.success).reduce((sum, r) => sum + r.duration, 0) / this.results.filter(r => r.success).length,
                avg_data_size: this.results.filter(r => r.success).reduce((sum, r) => sum + r.dataSize, 0) / this.results.filter(r => r.success).length
            },
            detailed_results: this.results
        };

        require('fs').writeFileSync('v3_comprehensive_results.json', JSON.stringify(reportData, null, 2));
        console.log('\n💾 Detailed results saved to v3_comprehensive_results.json');
    }

    async runAllTests() {
        console.log('🚀 Firecrawl v3.0.3 Comprehensive Test Suite');
        console.log('Testing all v2/v3 features with Steam pages\n');

        // Core extraction tests
        await this.testBasicJSON();
        await this.sleep(2000);
        
        await this.testSchemaJSON();
        await this.sleep(2000);
        
        await this.testMultipleFormats();
        await this.sleep(2000);
        
        await this.testGameList();
        await this.sleep(2000);
        
        // Format comparison tests
        await this.testJSONvsExtract();
        await this.sleep(2000);
        
        // Advanced features
        await this.testSummaryFormat();
        await this.sleep(2000);
        
        await this.testExtractFormat();
        await this.sleep(2000);
        
        await this.testCrawlWithJSON();
        await this.sleep(3000);
        
        // Performance test
        await this.testPerformanceStress();
        
        // Generate comprehensive report
        this.generateReport();
    }

    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}

// Run the comprehensive test suite
const runner = new V3TestRunner();
runner.runAllTests();