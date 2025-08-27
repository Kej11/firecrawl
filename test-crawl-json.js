import FirecrawlApp from '@mendable/firecrawl-js';
import dotenv from 'dotenv';

dotenv.config();

const app = new FirecrawlApp({ apiKey: process.env.FIRECRAWL_API_KEY });

// Schemas for different scenarios
const gameDetailSchema = {
    type: "object",
    properties: {
        title: { type: "string" },
        appId: { type: "string" },
        price: { type: "string" },
        developer: { type: "string" },
        reviews: { type: "string" },
        tags: { type: "array", items: { type: "string" } }
    }
};

const gameListSchema = {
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
                    discount: { type: "string" }
                }
            }
        }
    }
};

async function testCrawlGameList() {
    console.log('🔵 Crawl Test: Game List Page');
    console.log('URL: https://store.steampowered.com/search/?filter=topsellers');
    console.log('Goal: Crawl search results and extract game info from each page\n');
    
    const start = Date.now();
    
    try {
        const result = await app.crawl('https://store.steampowered.com/search/?filter=topsellers', {
            limit: 3,
            scrapeOptions: {
                formats: [{
                    type: "json",
                    prompt: "Extract game information including title, price, developer, and any visible details",
                    schema: gameDetailSchema
                }]
            }
        });
        
        const duration = (Date.now() - start) / 1000;
        
        console.log(`⏱️  Duration: ${duration}s`);
        console.log(`📦 Data Size: ${JSON.stringify(result).length} bytes`);
        console.log(`📄 Pages Crawled: ${result.data?.length || 0}`);
        
        console.log('\n📋 Crawl Results Structure:');
        console.log('- result.success:', result.success);
        console.log('- result.data length:', result.data?.length);
        
        if (result.data && result.data.length > 0) {
            console.log('\n🎯 Analysis of Crawled Pages:');
            
            result.data.forEach((page, index) => {
                console.log(`\n--- Page ${index + 1} ---`);
                console.log('URL:', page.url);
                console.log('Success:', page.success);
                console.log('Available data:', Object.keys(page));
                
                if (page.json) {
                    console.log('JSON extracted:', JSON.stringify(page.json, null, 2));
                } else {
                    console.log('No JSON data extracted');
                }
                
                if (page.markdown) {
                    console.log(`Markdown length: ${page.markdown.length} chars`);
                    console.log('First 200 chars:', page.markdown.substring(0, 200) + '...');
                }
            });
        }
        
        return result;
        
    } catch (error) {
        console.log(`❌ Failed: ${error.message}`);
        return null;
    }
}

async function testCrawlWithListExtraction() {
    console.log('\n' + '='.repeat(60));
    console.log('🔵 Crawl Test: Extract Game List from Search Page');
    console.log('Goal: Extract list of games from the search page itself\n');
    
    const start = Date.now();
    
    try {
        const result = await app.crawl('https://store.steampowered.com/search/?filter=topsellers', {
            limit: 1, // Just the search page itself
            scrapeOptions: {
                formats: [{
                    type: "json",
                    prompt: "Extract a list of games from this search results page. For each game, get the title, URL, price, and any discount information.",
                    schema: gameListSchema
                }]
            }
        });
        
        const duration = (Date.now() - start) / 1000;
        
        console.log(`⏱️  Duration: ${duration}s`);
        console.log(`📦 Data Size: ${JSON.stringify(result).length} bytes`);
        
        if (result.data && result.data.length > 0) {
            const page = result.data[0];
            console.log('\n📋 Search Page Results:');
            console.log('URL:', page.url);
            
            if (page.json && page.json.games) {
                console.log(`🎮 Games found: ${page.json.games.length}`);
                
                page.json.games.slice(0, 5).forEach((game, index) => {
                    console.log(`\n${index + 1}. ${game.title}`);
                    console.log(`   Price: ${game.price}`);
                    console.log(`   URL: ${game.url}`);
                    if (game.discount) console.log(`   Discount: ${game.discount}`);
                });
                
                if (page.json.games.length > 5) {
                    console.log(`   ... and ${page.json.games.length - 5} more games`);
                }
            } else {
                console.log('No games list extracted');
                console.log('Extracted data:', JSON.stringify(page.json, null, 2));
            }
        }
        
        return result;
        
    } catch (error) {
        console.log(`❌ Failed: ${error.message}`);
        return null;
    }
}

async function testCrawlIndividualGames() {
    console.log('\n' + '='.repeat(60));
    console.log('🔵 Crawl Test: Individual Game Pages');
    console.log('Goal: Crawl specific game URLs and extract detailed data\n');
    
    const gameUrls = [
        'https://store.steampowered.com/app/730/CounterStrike_2/',
        'https://store.steampowered.com/app/381210/Dead_by_Daylight/',
        'https://store.steampowered.com/app/570/Dota_2/'
    ];
    
    const start = Date.now();
    
    try {
        // Create a URL pattern that covers these games
        const result = await app.crawl('https://store.steampowered.com/app/730/CounterStrike_2/', {
            limit: 1, // Just this one game for testing
            scrapeOptions: {
                formats: [{
                    type: "json",
                    prompt: "Extract comprehensive game information including title, price, developer, publisher, release date, reviews, and tags",
                    schema: {
                        type: "object",
                        properties: {
                            title: { type: "string" },
                            appId: { type: "string" },
                            price: { type: "string" },
                            developer: { type: "string" },
                            publisher: { type: "string" },
                            releaseDate: { type: "string" },
                            reviews: {
                                type: "object",
                                properties: {
                                    summary: { type: "string" },
                                    percentage: { type: "string" }
                                }
                            },
                            tags: { type: "array", items: { type: "string" } }
                        }
                    }
                }]
            }
        });
        
        const duration = (Date.now() - start) / 1000;
        
        console.log(`⏱️  Duration: ${duration}s`);
        
        if (result.data && result.data.length > 0) {
            const game = result.data[0];
            console.log('\n🎮 Game Data Extracted:');
            console.log('URL:', game.url);
            
            if (game.json) {
                console.log('\n📊 Structured Data:');
                console.log(JSON.stringify(game.json, null, 2));
                
                // Analyze data quality
                const fields = Object.keys(game.json);
                const filledFields = fields.filter(field => 
                    game.json[field] && 
                    game.json[field] !== '' && 
                    game.json[field] !== null &&
                    (Array.isArray(game.json[field]) ? game.json[field].length > 0 : true)
                );
                
                console.log(`\n💎 Data Quality: ${filledFields.length}/${fields.length} fields filled`);
            }
        }
        
        return result;
        
    } catch (error) {
        console.log(`❌ Failed: ${error.message}`);
        return null;
    }
}

async function testCrawlVsScrapeComparison() {
    console.log('\n' + '='.repeat(60));
    console.log('🆚 Crawl vs Scrape Comparison');
    console.log('Same URL, same schema - comparing results\n');
    
    const url = 'https://store.steampowered.com/app/730/CounterStrike_2/';
    const testSchema = {
        type: "object",
        properties: {
            title: { type: "string" },
            price: { type: "string" },
            developer: { type: "string" },
            reviews: { type: "string" }
        }
    };
    
    // Test 1: Scrape
    console.log('🔵 Testing Scrape method...');
    const scrapeStart = Date.now();
    
    try {
        const scrapeResult = await app.scrape(url, {
            formats: [{
                type: "json",
                prompt: "Extract game title, price, developer, and reviews",
                schema: testSchema
            }]
        });
        
        const scrapeDuration = (Date.now() - scrapeStart) / 1000;
        console.log(`✅ Scrape: ${scrapeDuration}s`);
        console.log('Scrape result:', JSON.stringify(scrapeResult.json, null, 2));
        
        // Wait before next test
        await new Promise(resolve => setTimeout(resolve, 3000));
        
        // Test 2: Crawl
        console.log('\n🔵 Testing Crawl method...');
        const crawlStart = Date.now();
        
        const crawlResult = await app.crawl(url, {
            limit: 1,
            scrapeOptions: {
                formats: [{
                    type: "json",
                    prompt: "Extract game title, price, developer, and reviews",
                    schema: testSchema
                }]
            }
        });
        
        const crawlDuration = (Date.now() - crawlStart) / 1000;
        console.log(`✅ Crawl: ${crawlDuration}s`);
        
        if (crawlResult.data && crawlResult.data[0]) {
            console.log('Crawl result:', JSON.stringify(crawlResult.data[0].json, null, 2));
        }
        
        // Compare
        console.log('\n📊 Comparison:');
        console.log(`Speed: Scrape ${scrapeDuration}s vs Crawl ${crawlDuration}s`);
        console.log(`Data quality: Both should be identical for same URL`);
        
    } catch (error) {
        console.log(`❌ Comparison failed: ${error.message}`);
    }
}

async function runCrawlTests() {
    console.log('🕷️ Firecrawl Crawl + JSON Testing');
    console.log('Testing if crawl can extract structured data from game pages\n');
    
    // Test 1: Crawl game list page (follows links)
    await testCrawlGameList();
    
    await new Promise(resolve => setTimeout(resolve, 5000));
    
    // Test 2: Extract list from search page itself
    await testCrawlWithListExtraction();
    
    await new Promise(resolve => setTimeout(resolve, 5000));
    
    // Test 3: Crawl individual game pages
    await testCrawlIndividualGames();
    
    await new Promise(resolve => setTimeout(resolve, 5000));
    
    // Test 4: Compare crawl vs scrape
    await testCrawlVsScrapeComparison();
    
    console.log('\n✨ Crawl testing complete!');
    
    console.log('\n💡 Key Questions Answered:');
    console.log('1. Can crawl extract structured JSON from multiple pages? [See results above]');
    console.log('2. Can crawl go into game list and get individual game data? [See results above]');
    console.log('3. How does crawl+JSON compare to scrape+JSON? [See comparison above]');
}

runCrawlTests();