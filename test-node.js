import FirecrawlApp from '@mendable/firecrawl-js';
import dotenv from 'dotenv';

dotenv.config();

const app = new FirecrawlApp({ apiKey: process.env.FIRECRAWL_API_KEY });

async function testBasicScrape() {
    console.log('\n🔵 Testing Basic Scrape...');
    const start = Date.now();
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/app/730/CounterStrike_2/', {
            formats: ['markdown', 'html']
        });
        console.log(`✅ Success in ${(Date.now() - start) / 1000}s`);
        console.log(`  Markdown length: ${result.markdown?.length || 0}`);
        return result;
    } catch (error) {
        console.log(`❌ Failed: ${error.message}`);
    }
}

async function testJSONExtraction() {
    console.log('\n🔵 Testing JSON Extraction...');
    const start = Date.now();
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/app/730/CounterStrike_2/', {
            formats: [{
                type: 'json',
                schema: {
                    type: 'object',
                    properties: {
                        title: { type: 'string' },
                        price: { type: 'string' },
                        developer: { type: 'string' },
                        reviews: { type: 'string' }
                    }
                }
            }]
        });
        console.log(`✅ Success in ${(Date.now() - start) / 1000}s`);
        console.log('  Extracted:', JSON.stringify(result.json, null, 2));
        return result;
    } catch (error) {
        console.log(`❌ Failed: ${error.message}`);
    }
}

async function testCrawl() {
    console.log('\n🔵 Testing Crawl...');
    const start = Date.now();
    try {
        const result = await app.crawlUrl('https://store.steampowered.com/search/?filter=topsellers', {
            limit: 3,
            scrapeOptions: {
                formats: ['markdown']
            }
        });
        console.log(`✅ Success in ${(Date.now() - start) / 1000}s`);
        console.log(`  Pages crawled: ${result.data?.length || 0}`);
        return result;
    } catch (error) {
        console.log(`❌ Failed: ${error.message}`);
    }
}

async function runTests() {
    console.log('🚀 Firecrawl Node.js SDK Tests\n');
    
    await testBasicScrape();
    await testJSONExtraction();
    await testCrawl();
    
    console.log('\n✨ Tests complete!');
}

runTests();