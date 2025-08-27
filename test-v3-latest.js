import FirecrawlApp from '@mendable/firecrawl-js';
import dotenv from 'dotenv';

dotenv.config();

const app = new FirecrawlApp({ apiKey: process.env.FIRECRAWL_API_KEY });

console.log('🔍 Checking Firecrawl v3 SDK methods...');
console.log('Available methods:', Object.getOwnPropertyNames(Object.getPrototypeOf(app)));

async function testV3Methods() {
    console.log('\n🔵 Testing v3 SDK methods');
    
    // Try different method names
    const methods = ['scrape', 'scrapeUrl', 'scrape_url'];
    
    for (const method of methods) {
        if (typeof app[method] === 'function') {
            console.log(`✅ Method exists: app.${method}`);
            
            try {
                // Test v2 JSON format with this method
                const result = await app[method]('https://store.steampowered.com/app/730/CounterStrike_2/', {
                    formats: [{
                        type: "json",
                        prompt: "Extract the game title, price, and developer from this Steam page."
                    }]
                });
                
                console.log(`✅ SUCCESS with app.${method}()!`);
                console.log('Result:', JSON.stringify(result.json || result, null, 2));
                return result;
            } catch (error) {
                console.log(`❌ app.${method}() failed:`, error.message);
            }
        } else {
            console.log(`❌ Method missing: app.${method}`);
        }
    }
}

async function testV3SimpleFormat() {
    console.log('\n🔵 Testing simple string formats with v3');
    
    try {
        const result = await app.scrape('https://store.steampowered.com/app/730/CounterStrike_2/', {
            formats: ['json']
        });
        
        console.log('✅ Simple json format works!');
        console.log('Result:', JSON.stringify(result, null, 2));
        return result;
    } catch (error) {
        console.log('❌ Simple json format failed:', error.message);
    }
}

async function testV3Extract() {
    console.log('\n🔵 Testing extract format with v3');
    
    try {
        const result = await app.scrape('https://store.steampowered.com/app/730/CounterStrike_2/', {
            formats: ['extract'],
            extract: {
                prompt: "Extract game title, price, and developer from this Steam page"
            }
        });
        
        console.log('✅ Extract format works!');
        console.log('Result:', JSON.stringify(result.extract || result, null, 2));
        return result;
    } catch (error) {
        console.log('❌ Extract format failed:', error.message);
    }
}

async function runV3Tests() {
    console.log('🚀 Testing Latest Firecrawl v3.0.3 SDK\n');
    
    await testV3Methods();
    await testV3SimpleFormat();
    await testV3Extract();
    
    console.log('\n✨ v3 SDK testing complete!');
}

runV3Tests();