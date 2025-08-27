import FirecrawlApp from '@mendable/firecrawl-js';
import dotenv from 'dotenv';

dotenv.config();

const app = new FirecrawlApp({ apiKey: process.env.FIRECRAWL_API_KEY });

async function testCorrectV2Format() {
    console.log('🔵 Testing CORRECT v2 JSON format from migration guide');
    console.log('Format: { type: "json", prompt: "...", schema: {...} }');
    
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/app/730/CounterStrike_2/', {
            formats: [{
                type: "json",
                prompt: "Extract the game title, current price, developer, and user review summary from this Steam page.",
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
        
        console.log('✅ SUCCESS! v2 JSON format works!');
        console.log('Extracted:', JSON.stringify(result.json, null, 2));
        return result;
    } catch (error) {
        console.log('❌ Failed:', error.message);
        return null;
    }
}

async function testV2WithoutSchema() {
    console.log('\n🔵 Testing v2 JSON format WITHOUT schema');
    console.log('Format: { type: "json", prompt: "..." }');
    
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/app/730/CounterStrike_2/', {
            formats: [{
                type: "json", 
                prompt: "Extract the game title, price, developer, publisher, and top 3 tags from this Steam game page."
            }]
        });
        
        console.log('✅ SUCCESS!');
        console.log('Extracted:', JSON.stringify(result.json, null, 2));
        return result;
    } catch (error) {
        console.log('❌ Failed:', error.message);
        return null;
    }
}

async function testMultipleFormats() {
    console.log('\n🔵 Testing v2 JSON + other formats');
    
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/app/381210/Dead_by_Daylight/', {
            formats: [
                "markdown",
                {
                    type: "json",
                    prompt: "Extract game information including title, price, developer, and review score.",
                    schema: {
                        type: "object",
                        properties: {
                            title: { type: "string" },
                            price: { type: "string" },
                            developer: { type: "string" },
                            reviewScore: { type: "string" }
                        }
                    }
                }
            ]
        });
        
        console.log('✅ SUCCESS!');
        console.log('Markdown length:', result.markdown?.length || 0);
        console.log('JSON extracted:', JSON.stringify(result.json, null, 2));
        return result;
    } catch (error) {
        console.log('❌ Failed:', error.message);
        return null;
    }
}

async function testComplexSchema() {
    console.log('\n🔵 Testing v2 JSON with complex nested schema');
    
    const complexSchema = {
        type: "object",
        properties: {
            title: { type: "string" },
            pricing: {
                type: "object",
                properties: {
                    current: { type: "string" },
                    original: { type: "string" },
                    discount: { type: "string" }
                }
            },
            developer: { type: "string" },
            publisher: { type: "string" },
            reviews: {
                type: "object",
                properties: {
                    summary: { type: "string" },
                    percentage: { type: "string" },
                    count: { type: "string" }
                }
            },
            tags: {
                type: "array",
                items: { type: "string" }
            },
            releaseDate: { type: "string" }
        }
    };
    
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/app/730/CounterStrike_2/', {
            formats: [{
                type: "json",
                prompt: `Extract comprehensive game information from this Steam page:
                - Game title
                - Pricing (current price, original price if discounted, discount percentage)  
                - Developer and publisher
                - Review information (summary like "Very Positive", percentage, total count)
                - Game tags (array of strings)
                - Release date
                Format the pricing as nested object with current/original/discount fields.`,
                schema: complexSchema
            }]
        });
        
        console.log('✅ SUCCESS with complex schema!');
        console.log('Extracted:', JSON.stringify(result.json, null, 2));
        return result;
    } catch (error) {
        console.log('❌ Failed:', error.message);
        return null;
    }
}

async function runV2Tests() {
    console.log('🚀 Testing ACTUAL v2 JSON Format from Migration Guide\n');
    
    const results = [];
    
    results.push(await testCorrectV2Format());
    await new Promise(resolve => setTimeout(resolve, 3000));
    
    results.push(await testV2WithoutSchema());
    await new Promise(resolve => setTimeout(resolve, 3000));
    
    results.push(await testMultipleFormats());
    await new Promise(resolve => setTimeout(resolve, 3000));
    
    results.push(await testComplexSchema());
    
    // Summary
    console.log('\n' + '='.repeat(60));
    console.log('📊 v2 JSON Format Test Results\n');
    
    const successful = results.filter(r => r !== null).length;
    console.log(`✅ Successful: ${successful}/${results.length}`);
    
    if (successful > 0) {
        console.log('\n🎉 v2 JSON format DOES work when following migration guide correctly!');
        console.log('📝 Key requirements:');
        console.log('  1. Use object format: { type: "json", prompt: "...", schema?: {...} }');
        console.log('  2. Always include prompt field');
        console.log('  3. Schema is optional but recommended');
    } else {
        console.log('\n😞 v2 JSON format still not working');
    }
}

runV2Tests();