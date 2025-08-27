import FirecrawlApp from '@mendable/firecrawl-js';
import dotenv from 'dotenv';

dotenv.config();

const app = new FirecrawlApp({ apiKey: process.env.FIRECRAWL_API_KEY });

async function debugExtractFormats() {
    const url = 'https://store.steampowered.com/app/730/CounterStrike_2/';
    
    console.log('🔍 Debugging Extract Format Issues\n');
    
    // Test 1: Original extract format (v1 style)
    console.log('🔵 Test 1: Extract with formats array + extract options');
    try {
        const result1 = await app.scrape(url, {
            formats: ["extract"],
            extract: {
                prompt: "Extract game title, price, and developer"
            }
        });
        console.log('✅ SUCCESS:', JSON.stringify(result1, null, 2));
    } catch (error) {
        console.log('❌ FAILED:', error.message);
        console.log('Full error:', error);
    }
    
    await new Promise(resolve => setTimeout(resolve, 3000));
    
    // Test 2: Extract as object in formats array
    console.log('\n🔵 Test 2: Extract as object in formats array');
    try {
        const result2 = await app.scrape(url, {
            formats: [{
                type: "extract",
                prompt: "Extract game title, price, and developer"
            }]
        });
        console.log('✅ SUCCESS:', JSON.stringify(result2, null, 2));
    } catch (error) {
        console.log('❌ FAILED:', error.message);
    }
    
    await new Promise(resolve => setTimeout(resolve, 3000));
    
    // Test 3: Check if there's a dedicated extract method
    console.log('\n🔵 Test 3: Check for dedicated extract method');
    if (typeof app.extract === 'function') {
        try {
            const result3 = await app.extract([url], {
                prompt: "Extract game title, price, and developer"
            });
            console.log('✅ SUCCESS with app.extract():', JSON.stringify(result3, null, 2));
        } catch (error) {
            console.log('❌ app.extract() FAILED:', error.message);
        }
    } else {
        console.log('❌ No app.extract() method found');
    }
    
    await new Promise(resolve => setTimeout(resolve, 3000));
    
    // Test 4: Try LLM extract format (from docs)
    console.log('\n🔵 Test 4: LLM Extract format from docs');
    try {
        const result4 = await app.scrape(url, {
            formats: ["llm-extract"],
            extract: {
                prompt: "Extract game title, price, and developer"
            }
        });
        console.log('✅ SUCCESS with llm-extract:', JSON.stringify(result4, null, 2));
    } catch (error) {
        console.log('❌ llm-extract FAILED:', error.message);
    }
    
    console.log('\n🔍 Available app methods:');
    console.log(Object.getOwnPropertyNames(Object.getPrototypeOf(app)));
    
    console.log('\n💡 Checking SDK documentation compatibility...');
}

debugExtractFormats();