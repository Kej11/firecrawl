import FirecrawlApp from '@mendable/firecrawl-js';
import dotenv from 'dotenv';

dotenv.config();

const app = new FirecrawlApp({ apiKey: process.env.FIRECRAWL_API_KEY });

async function testExtractMethod() {
    console.log('🔍 Testing Correct Extract Method (v2 API)\n');
    
    const url = 'https://store.steampowered.com/app/730/CounterStrike_2/';
    
    // Schema for game data
    const gameSchema = {
        type: "object",
        properties: {
            title: { type: "string", description: "Game title" },
            price: { type: "string", description: "Current price" },
            developer: { type: "string", description: "Developer name" },
            publisher: { type: "string", description: "Publisher name" },
            reviews: { type: "string", description: "Review summary" },
            releaseDate: { type: "string", description: "Release date" },
            tags: { type: "array", items: { type: "string" }, description: "Game tags" }
        }
    };
    
    // Test 1: Extract with prompt only
    console.log('🔵 Test 1: Extract with prompt only');
    const start1 = Date.now();
    
    try {
        const result1 = await app.extract({
            urls: [url],
            prompt: "Extract game title, price, developer, publisher, reviews, release date, and popular tags from this Steam game page"
        });
        
        const duration1 = (Date.now() - start1) / 1000;
        console.log(`✅ Extract (prompt): ${duration1.toFixed(2)}s`);
        console.log('Data:', JSON.stringify(result1.data?.[0]?.extract || result1, null, 2));
        console.log(`Size: ${JSON.stringify(result1).length} bytes`);
        
    } catch (error) {
        console.log('❌ Extract (prompt) failed:', error.message);
    }
    
    await new Promise(resolve => setTimeout(resolve, 3000));
    
    // Test 2: Extract with schema
    console.log('\n🔵 Test 2: Extract with schema');
    const start2 = Date.now();
    
    try {
        const result2 = await app.extract({
            urls: [url],
            prompt: "Extract comprehensive game information",
            schema: gameSchema
        });
        
        const duration2 = (Date.now() - start2) / 1000;
        console.log(`✅ Extract (schema): ${duration2.toFixed(2)}s`);
        console.log('Data:', JSON.stringify(result2.data?.[0]?.extract || result2, null, 2));
        console.log(`Size: ${JSON.stringify(result2).length} bytes`);
        
    } catch (error) {
        console.log('❌ Extract (schema) failed:', error.message);
    }
    
    await new Promise(resolve => setTimeout(resolve, 3000));
    
    // Test 3: Compare with Scrape JSON
    console.log('\n🆚 Performance Comparison');
    const start3 = Date.now();
    
    try {
        const scrapeResult = await app.scrape(url, {
            formats: [{
                type: "json",
                prompt: "Extract comprehensive game information",
                schema: gameSchema
            }]
        });
        
        const duration3 = (Date.now() - start3) / 1000;
        console.log(`✅ Scrape JSON: ${duration3.toFixed(2)}s`);
        console.log('Data fields:', Object.keys(scrapeResult.json || {}).length);
        console.log(`Size: ${JSON.stringify(scrapeResult.json).length} bytes`);
        
        console.log('\n📊 Method Comparison:');
        console.log('Extract: Dedicated endpoint for structured extraction');
        console.log('Scrape JSON: Inline extraction during scraping');
        
    } catch (error) {
        console.log('❌ Scrape JSON failed:', error.message);
    }
}

testExtractMethod();