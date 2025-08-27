import FirecrawlApp from '@mendable/firecrawl-js';
import dotenv from 'dotenv';

dotenv.config();

const app = new FirecrawlApp({ apiKey: process.env.FIRECRAWL_API_KEY });

// Test data
const gameSchema = {
    type: 'object',
    properties: {
        title: { type: 'string' },
        price: { type: 'string' },
        developer: { type: 'string' },
        publisher: { type: 'string' },
        reviews: { type: 'string' },
        tags: { type: 'array', items: { type: 'string' } }
    }
};

async function testBasicScrape() {
    console.log('\n🔵 Testing Basic Scrape (Markdown + HTML)...');
    const start = Date.now();
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/app/730/CounterStrike_2/', {
            formats: ['markdown', 'html', 'links']
        });
        const elapsed = (Date.now() - start) / 1000;
        console.log(`✅ Success in ${elapsed}s`);
        console.log(`  • Markdown: ${result.markdown?.length || 0} chars`);
        console.log(`  • HTML: ${result.html?.length || 0} chars`);
        console.log(`  • Links: ${result.links?.length || 0} found`);
        return { success: true, time: elapsed, data: result };
    } catch (error) {
        console.log(`❌ Failed: ${error.message}`);
        return { success: false, error: error.message };
    }
}

async function testJSONExtraction() {
    console.log('\n🔵 Testing JSON Extraction (with schema)...');
    const start = Date.now();
    try {
        // According to docs, JSON extraction should be a string format with separate schema
        const result = await app.scrapeUrl('https://store.steampowered.com/app/730/CounterStrike_2/', {
            formats: ['json'],
            jsonSchema: gameSchema
        });
        const elapsed = (Date.now() - start) / 1000;
        console.log(`✅ Success in ${elapsed}s`);
        console.log('  Extracted data:', JSON.stringify(result.json, null, 2));
        return { success: true, time: elapsed, data: result };
    } catch (error) {
        console.log(`❌ Failed: ${error.message}`);
        return { success: false, error: error.message };
    }
}

async function testExtractWithPrompt() {
    console.log('\n🔵 Testing Extract Format (LLM-based)...');
    const start = Date.now();
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/app/381210/Dead_by_Daylight/', {
            formats: ['extract'],
            extract: {
                prompt: 'Extract the game title, current price, developer name, and user review summary',
                schema: gameSchema
            }
        });
        const elapsed = (Date.now() - start) / 1000;
        console.log(`✅ Success in ${elapsed}s`);
        console.log('  Extracted:', JSON.stringify(result.extract, null, 2));
        return { success: true, time: elapsed, data: result };
    } catch (error) {
        console.log(`❌ Failed: ${error.message}`);
        return { success: false, error: error.message };
    }
}

async function testCrawl() {
    console.log('\n🔵 Testing Crawl (multiple pages)...');
    const start = Date.now();
    try {
        const result = await app.crawlUrl('https://store.steampowered.com/search/?filter=topsellers', {
            limit: 3,
            scrapeOptions: {
                formats: ['markdown', 'links']
            }
        });
        const elapsed = (Date.now() - start) / 1000;
        console.log(`✅ Success in ${elapsed}s`);
        console.log(`  • Pages crawled: ${result.data?.length || 0}`);
        if (result.data?.length > 0) {
            console.log(`  • First page markdown: ${result.data[0].markdown?.length || 0} chars`);
            console.log(`  • Total content: ${result.data.reduce((sum, p) => sum + (p.markdown?.length || 0), 0)} chars`);
        }
        return { success: true, time: elapsed, data: result };
    } catch (error) {
        console.log(`❌ Failed: ${error.message}`);
        return { success: false, error: error.message };
    }
}

async function testBatchScrape() {
    console.log('\n🔵 Testing Batch Scrape...');
    const urls = [
        'https://store.steampowered.com/app/730/CounterStrike_2/',
        'https://store.steampowered.com/app/570/Dota_2/',
        'https://store.steampowered.com/app/440/Team_Fortress_2/'
    ];
    const start = Date.now();
    try {
        const result = await app.batchScrapeUrls(urls, {
            formats: ['markdown']
        });
        const elapsed = (Date.now() - start) / 1000;
        console.log(`✅ Success in ${elapsed}s`);
        console.log(`  • URLs processed: ${result.data?.length || 0}/${urls.length}`);
        return { success: true, time: elapsed, data: result };
    } catch (error) {
        console.log(`❌ Failed: ${error.message}`);
        return { success: false, error: error.message };
    }
}

async function testSummary() {
    console.log('\n🔵 Testing Summary Format...');
    const start = Date.now();
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/app/1091500/Cyberpunk_2077/', {
            formats: ['summary', 'markdown']
        });
        const elapsed = (Date.now() - start) / 1000;
        console.log(`✅ Success in ${elapsed}s`);
        console.log('  Summary:', result.summary);
        return { success: true, time: elapsed, data: result };
    } catch (error) {
        console.log(`❌ Failed: ${error.message}`);
        return { success: false, error: error.message };
    }
}

async function runAllTests() {
    console.log('🚀 Firecrawl Node.js SDK - Complete Test Suite\n');
    console.log('Testing all features with Steam pages...\n');
    
    const results = [];
    
    // Run all tests
    results.push(await testBasicScrape());
    results.push(await testJSONExtraction());
    results.push(await testExtractWithPrompt());
    results.push(await testSummary());
    results.push(await testBatchScrape());
    results.push(await testCrawl());
    
    // Summary
    console.log('\n' + '='.repeat(60));
    console.log('📊 Test Summary\n');
    
    const successful = results.filter(r => r.success).length;
    const totalTime = results.reduce((sum, r) => sum + (r.time || 0), 0);
    
    console.log(`✅ Successful: ${successful}/${results.length}`);
    console.log(`⏱️  Total time: ${totalTime.toFixed(2)}s`);
    console.log(`⚡ Average time: ${(totalTime / results.length).toFixed(2)}s`);
    
    console.log('\n✨ Node.js SDK testing complete!');
}

runAllTests();