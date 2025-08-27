import FirecrawlApp from '@mendable/firecrawl-js';
import dotenv from 'dotenv';

dotenv.config();

const app = new FirecrawlApp({ apiKey: process.env.FIRECRAWL_API_KEY });

// Define schemas for different Steam page types
const schemas = {
    // Schema for individual game pages
    gameDetail: {
        type: 'object',
        properties: {
            title: { type: 'string', description: 'Game title' },
            appId: { type: 'string', description: 'Steam App ID from URL' },
            price: {
                type: 'object',
                properties: {
                    current: { type: 'string', description: 'Current price or "Free to Play"' },
                    original: { type: 'string', description: 'Original price if discounted' },
                    discount: { type: 'string', description: 'Discount percentage' }
                }
            },
            developer: { type: 'string', description: 'Game developer' },
            publisher: { type: 'string', description: 'Game publisher' },
            releaseDate: { type: 'string', description: 'Release date' },
            description: { type: 'string', description: 'Game description' },
            reviews: {
                type: 'object',
                properties: {
                    summary: { type: 'string', description: 'Review summary (e.g., "Very Positive")' },
                    percentage: { type: 'string', description: 'Positive review percentage' },
                    count: { type: 'string', description: 'Total number of reviews' }
                }
            },
            tags: {
                type: 'array',
                items: { type: 'string' },
                description: 'Game tags/genres'
            },
            systemRequirements: {
                type: 'object',
                properties: {
                    minimum: { type: 'string', description: 'Minimum system requirements' },
                    recommended: { type: 'string', description: 'Recommended system requirements' }
                }
            }
        },
        required: ['title']
    },
    
    // Schema for game list/search pages
    gameList: {
        type: 'object',
        properties: {
            searchResults: {
                type: 'array',
                items: {
                    type: 'object',
                    properties: {
                        title: { type: 'string' },
                        url: { type: 'string' },
                        price: { type: 'string' },
                        discount: { type: 'string' },
                        tags: { type: 'array', items: { type: 'string' } }
                    }
                },
                description: 'List of games from search results'
            },
            totalResults: { type: 'string', description: 'Total number of results' }
        }
    }
};

// Test functions for different JSON extraction methods
async function testMethod1_FormatsArray() {
    console.log('\n🔵 Method 1: Using formats array with "json" string');
    console.log('According to v2 docs: formats: ["json"] with separate schema');
    
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/app/730/CounterStrike_2/', {
            formats: ['json'],
            jsonSchema: schemas.gameDetail
        });
        
        console.log('✅ Success!');
        console.log('Extracted:', JSON.stringify(result.json, null, 2));
        return result;
    } catch (error) {
        console.log('❌ Failed:', error.message);
        return null;
    }
}

async function testMethod2_FormatsObject() {
    console.log('\n🔵 Method 2: Using formats with object (v2 migration guide)');
    console.log('According to migration: formats: [{ type: "json", schema: {...} }]');
    
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/app/730/CounterStrike_2/', {
            formats: [{
                type: 'json',
                schema: schemas.gameDetail
            }]
        });
        
        console.log('✅ Success!');
        console.log('Extracted:', JSON.stringify(result.json, null, 2));
        return result;
    } catch (error) {
        console.log('❌ Failed:', error.message);
        return null;
    }
}

async function testMethod3_ExtractFormat() {
    console.log('\n🔵 Method 3: Using "extract" format with prompt');
    console.log('LLM-based extraction with natural language prompt');
    
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/app/730/CounterStrike_2/', {
            formats: ['extract'],
            extract: {
                prompt: `Extract the following information from this Steam game page:
                - Game title
                - Current price (or "Free to Play")
                - Original price and discount if applicable
                - Developer and publisher names
                - Release date
                - User review summary and percentage
                - Top 5 game tags
                - Brief game description (max 200 chars)`,
                schema: schemas.gameDetail
            }
        });
        
        console.log('✅ Success!');
        console.log('Extracted:', JSON.stringify(result.extract, null, 2));
        return result;
    } catch (error) {
        console.log('❌ Failed:', error.message);
        return null;
    }
}

async function testMethod4_OnlySchema() {
    console.log('\n🔵 Method 4: Direct schema parameter');
    console.log('Testing with schema as direct parameter');
    
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/app/730/CounterStrike_2/', {
            schema: schemas.gameDetail
        });
        
        console.log('✅ Success!');
        console.log('Result keys:', Object.keys(result));
        if (result.data) {
            console.log('Extracted:', JSON.stringify(result.data, null, 2));
        }
        return result;
    } catch (error) {
        console.log('❌ Failed:', error.message);
        return null;
    }
}

async function testMethod5_JsonWithPrompt() {
    console.log('\n🔵 Method 5: JSON format with prompt (v2 style)');
    console.log('According to docs: { type: "json", prompt: "...", schema: {...} }');
    
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/app/381210/Dead_by_Daylight/', {
            formats: [{
                type: 'json',
                prompt: 'Extract game information including price, developer, and reviews',
                schema: schemas.gameDetail
            }]
        });
        
        console.log('✅ Success!');
        console.log('Extracted:', JSON.stringify(result.json, null, 2));
        return result;
    } catch (error) {
        console.log('❌ Failed:', error.message);
        return null;
    }
}

async function testWorkingApproach() {
    console.log('\n🟢 Working Approach: Markdown + Manual Parsing');
    console.log('Get markdown and parse it ourselves');
    
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/app/730/CounterStrike_2/', {
            formats: ['markdown', 'links']
        });
        
        console.log('✅ Success! Got markdown:', result.markdown.length, 'chars');
        
        // Manual extraction from markdown
        const extracted = {
            title: extractTitle(result.markdown),
            price: extractPrice(result.markdown),
            developer: extractDeveloper(result.markdown),
            reviews: extractReviews(result.markdown),
            tags: extractTags(result.markdown)
        };
        
        console.log('Manually extracted:', JSON.stringify(extracted, null, 2));
        return extracted;
    } catch (error) {
        console.log('❌ Failed:', error.message);
        return null;
    }
}

// Helper functions for manual extraction
function extractTitle(markdown) {
    const match = markdown.match(/^#\s+(.+?)$/m) || 
                  markdown.match(/Counter-Strike\s+2/) ||
                  markdown.match(/\*\*Title:\*\*\s+(.+?)$/m);
    return match ? match[1] || match[0] : 'Unknown';
}

function extractPrice(markdown) {
    if (markdown.includes('Free To Play') || markdown.includes('Free to Play')) {
        return 'Free to Play';
    }
    const match = markdown.match(/\$[\d.]+/) || markdown.match(/[\d.]+\s*USD/);
    return match ? match[0] : 'Unknown';
}

function extractDeveloper(markdown) {
    const match = markdown.match(/Developer:?\s*\[?([^\]\n]+)/i) ||
                  markdown.match(/\*\*Developer:\*\*\s*\[?([^\]\n]+)/);
    return match ? match[1].trim() : 'Unknown';
}

function extractReviews(markdown) {
    const summary = markdown.match(/Very Positive|Mostly Positive|Mixed|Mostly Negative|Very Negative|Overwhelmingly Positive/);
    const percentage = markdown.match(/(\d+)%\s+of\s+the\s+[\d,]+\s+user\s+reviews/);
    
    return {
        summary: summary ? summary[0] : 'Unknown',
        percentage: percentage ? percentage[1] + '%' : 'Unknown'
    };
}

function extractTags(markdown) {
    const tagSection = markdown.match(/Popular user-defined tags[^:]*:\s*([^\n]+)/);
    if (tagSection) {
        return tagSection[1].split(/[\[\],]/)
            .map(tag => tag.trim())
            .filter(tag => tag && !tag.includes('(') && !tag.includes('?'))
            .slice(0, 5);
    }
    return [];
}

async function testGameListPage() {
    console.log('\n🔵 Testing Game List Page Extraction');
    
    try {
        const result = await app.scrapeUrl('https://store.steampowered.com/search/?filter=topsellers', {
            formats: ['extract'],
            extract: {
                prompt: `Extract a list of games from this search results page. For each game, include:
                - Game title
                - Price (current price)
                - Discount percentage if on sale
                - URL to the game page
                Limit to first 10 games.`,
                schema: schemas.gameList
            }
        });
        
        console.log('✅ Success!');
        console.log('Extracted:', JSON.stringify(result.extract, null, 2));
        return result;
    } catch (error) {
        console.log('❌ Failed:', error.message);
        return null;
    }
}

async function runAllTests() {
    console.log('🚀 Firecrawl JSON Extraction Tests\n');
    console.log('Testing different methods to get JSON extraction working...\n');
    
    const results = [];
    
    // Try all methods
    results.push(await testMethod1_FormatsArray());
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    results.push(await testMethod2_FormatsObject());
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    results.push(await testMethod3_ExtractFormat());
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    results.push(await testMethod4_OnlySchema());
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    results.push(await testMethod5_JsonWithPrompt());
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    results.push(await testWorkingApproach());
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    results.push(await testGameListPage());
    
    // Summary
    console.log('\n' + '='.repeat(60));
    console.log('📊 Summary of JSON Extraction Methods\n');
    
    const successful = results.filter(r => r !== null).length;
    console.log(`✅ Successful methods: ${successful}/${results.length}`);
    
    console.log('\n📝 Recommendations:');
    console.log('1. Use "extract" format with prompt for LLM-based extraction');
    console.log('2. Get markdown and parse manually for reliability');
    console.log('3. JSON schema extraction seems broken in current SDK');
    
    console.log('\n✨ Testing complete!');
}

runAllTests();