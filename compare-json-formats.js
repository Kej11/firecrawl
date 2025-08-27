import FirecrawlApp from '@mendable/firecrawl-js';
import dotenv from 'dotenv';

dotenv.config();

const app = new FirecrawlApp({ apiKey: process.env.FIRECRAWL_API_KEY });

// Test URL
const steamUrl = 'https://store.steampowered.com/app/730/CounterStrike_2/';

async function testBasicJSONFormat() {
    console.log('🔵 JSON v2 Format (Basic - No Schema)');
    console.log('Using: { type: "json", prompt: "..." }\n');
    
    const start = Date.now();
    
    try {
        const result = await app.scrape(steamUrl, {
            formats: [{
                type: "json",
                prompt: "Extract game title, price, developer, and basic information from this Steam page"
            }]
        });
        
        const duration = (Date.now() - start) / 1000;
        const dataSize = JSON.stringify(result.json).length;
        
        console.log(`⏱️  Duration: ${duration}s`);
        console.log(`📦 Data Size: ${dataSize} bytes`);
        console.log(`🎯 Fields Found: ${Object.keys(result.json).length}`);
        console.log('\n📋 Extracted Data:');
        console.log(JSON.stringify(result.json, null, 2));
        
        return {
            method: 'Basic JSON',
            duration,
            dataSize,
            fieldCount: Object.keys(result.json).length,
            data: result.json
        };
        
    } catch (error) {
        console.log(`❌ Failed: ${error.message}`);
        return null;
    }
}

async function testSchemaJSONFormat() {
    console.log('\n' + '='.repeat(60));
    console.log('🔵 JSON + Schema Format (Structured)');
    console.log('Using: { type: "json", prompt: "...", schema: {...} }\n');
    
    // Comprehensive schema
    const gameSchema = {
        type: "object",
        properties: {
            title: { 
                type: "string",
                description: "Game title"
            },
            appId: { 
                type: "string",
                description: "Steam App ID from URL"
            },
            pricing: {
                type: "object",
                properties: {
                    current: { type: "string", description: "Current price" },
                    original: { type: "string", description: "Original price if discounted" },
                    discount: { type: "string", description: "Discount percentage" },
                    isFree: { type: "boolean", description: "Is the game free" }
                }
            },
            developer: { 
                type: "string",
                description: "Game developer company"
            },
            publisher: { 
                type: "string",
                description: "Game publisher company"
            },
            releaseDate: { 
                type: "string",
                description: "Game release date"
            },
            description: { 
                type: "string",
                description: "Game description/summary"
            },
            reviews: {
                type: "object",
                properties: {
                    summary: { type: "string", description: "Review summary (e.g., Very Positive)" },
                    percentage: { type: "string", description: "Positive review percentage" },
                    totalCount: { type: "string", description: "Total number of reviews" },
                    recent: { type: "string", description: "Recent review trend" }
                }
            },
            tags: {
                type: "array",
                items: { type: "string" },
                description: "Game tags/genres",
                maxItems: 10
            },
            systemRequirements: {
                type: "object",
                properties: {
                    minimum: { type: "string", description: "Minimum system requirements" },
                    recommended: { type: "string", description: "Recommended system requirements" }
                }
            },
            features: {
                type: "array",
                items: { type: "string" },
                description: "Game features (multiplayer, achievements, etc.)"
            },
            media: {
                type: "object",
                properties: {
                    headerImage: { type: "string", description: "Main game image URL" },
                    screenshots: { 
                        type: "array", 
                        items: { type: "string" },
                        description: "Screenshot URLs"
                    }
                }
            },
            steamDeckCompatibility: {
                type: "string",
                description: "Steam Deck compatibility status"
            }
        },
        required: ["title", "developer"]
    };
    
    const start = Date.now();
    
    try {
        const result = await app.scrape(steamUrl, {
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
                - Media (header image, screenshots)
                - Steam Deck compatibility status
                
                Be thorough and extract as much detail as possible.`,
                schema: gameSchema
            }]
        });
        
        const duration = (Date.now() - start) / 1000;
        const dataSize = JSON.stringify(result.json).length;
        const fieldCount = countNestedFields(result.json);
        
        console.log(`⏱️  Duration: ${duration}s`);
        console.log(`📦 Data Size: ${dataSize} bytes`);
        console.log(`🎯 Total Fields: ${fieldCount}`);
        console.log('\n📋 Extracted Data:');
        console.log(JSON.stringify(result.json, null, 2));
        
        return {
            method: 'Schema JSON',
            duration,
            dataSize,
            fieldCount,
            data: result.json
        };
        
    } catch (error) {
        console.log(`❌ Failed: ${error.message}`);
        return null;
    }
}

async function testPromptVariations() {
    console.log('\n' + '='.repeat(60));
    console.log('🔵 Prompt Variations Comparison');
    console.log('Testing different prompt styles with same schema\n');
    
    const simpleSchema = {
        type: "object",
        properties: {
            title: { type: "string" },
            price: { type: "string" },
            developer: { type: "string" },
            reviewScore: { type: "string" }
        }
    };
    
    const prompts = [
        {
            name: "Simple Prompt",
            text: "Extract title, price, developer, and review score"
        },
        {
            name: "Detailed Prompt", 
            text: "Extract the game title, current price (including if it's free), developer company name, and user review score summary from this Steam game page"
        },
        {
            name: "Specific Prompt",
            text: "From this Steam page, find: 1) The exact game title, 2) The current price or 'Free to Play', 3) The developer company, 4) The review summary like 'Very Positive' or percentage"
        }
    ];
    
    const results = [];
    
    for (const prompt of prompts) {
        console.log(`\n🎯 Testing: ${prompt.name}`);
        const start = Date.now();
        
        try {
            const result = await app.scrape(steamUrl, {
                formats: [{
                    type: "json",
                    prompt: prompt.text,
                    schema: simpleSchema
                }]
            });
            
            const duration = (Date.now() - start) / 1000;
            console.log(`✅ Success in ${duration}s`);
            console.log('Result:', JSON.stringify(result.json, null, 2));
            
            results.push({
                name: prompt.name,
                duration,
                data: result.json
            });
            
        } catch (error) {
            console.log(`❌ Failed: ${error.message}`);
        }
        
        // Rate limiting
        await new Promise(resolve => setTimeout(resolve, 3000));
    }
    
    return results;
}

function countNestedFields(obj, count = 0) {
    if (typeof obj !== 'object' || obj === null) return count;
    
    for (const key in obj) {
        count++;
        if (typeof obj[key] === 'object' && obj[key] !== null) {
            count = countNestedFields(obj[key], count);
        }
    }
    return count;
}

function compareResults(basicResult, schemaResult) {
    console.log('\n' + '='.repeat(80));
    console.log('📊 COMPARISON ANALYSIS\n');
    
    if (!basicResult || !schemaResult) {
        console.log('❌ Cannot compare - one or both tests failed');
        return;
    }
    
    // Performance comparison
    console.log('⚡ PERFORMANCE:');
    console.log(`  Basic JSON:  ${basicResult.duration.toFixed(2)}s (${basicResult.dataSize} bytes)`);
    console.log(`  Schema JSON: ${schemaResult.duration.toFixed(2)}s (${schemaResult.dataSize} bytes)`);
    
    const speedDiff = ((schemaResult.duration - basicResult.duration) / basicResult.duration * 100);
    const sizeDiff = ((schemaResult.dataSize - basicResult.dataSize) / basicResult.dataSize * 100);
    
    console.log(`  Speed diff:  ${speedDiff > 0 ? '+' : ''}${speedDiff.toFixed(1)}%`);
    console.log(`  Size diff:   ${sizeDiff > 0 ? '+' : ''}${sizeDiff.toFixed(1)}%`);
    
    // Data structure comparison
    console.log('\n📋 DATA STRUCTURE:');
    console.log(`  Basic JSON:  ${basicResult.fieldCount} fields`);
    console.log(`  Schema JSON: ${schemaResult.fieldCount} fields`);
    
    // Field analysis
    console.log('\n🎯 FIELD ANALYSIS:');
    
    const basicFields = Object.keys(basicResult.data);
    const schemaFields = getAllNestedKeys(schemaResult.data);
    
    console.log('  Basic JSON fields:', basicFields.join(', '));
    console.log('  Schema JSON fields:', schemaFields.slice(0, 10).join(', '), schemaFields.length > 10 ? '...' : '');
    
    // Data quality comparison
    console.log('\n💎 DATA QUALITY:');
    
    // Check completeness
    const basicComplete = basicFields.filter(f => basicResult.data[f] && basicResult.data[f] !== '').length;
    const schemaComplete = countCompleteFields(schemaResult.data);
    
    console.log(`  Basic JSON:  ${basicComplete}/${basicFields.length} fields completed (${(basicComplete/basicFields.length*100).toFixed(0)}%)`);
    console.log(`  Schema JSON: ${schemaComplete}/${schemaFields.length} fields completed (${(schemaComplete/schemaFields.length*100).toFixed(0)}%)`);
    
    // Recommendations
    console.log('\n💡 RECOMMENDATIONS:');
    
    if (basicResult.duration < schemaResult.duration) {
        console.log('  ⚡ Use Basic JSON for speed-critical applications');
    }
    
    if (schemaResult.fieldCount > basicResult.fieldCount * 1.5) {
        console.log('  📊 Use Schema JSON for comprehensive data extraction');
    }
    
    if (sizeDiff > 50) {
        console.log('  💾 Schema JSON provides significantly more data');
    }
    
    console.log('  🎯 Basic JSON: Good for simple, fast queries');
    console.log('  🏗️  Schema JSON: Best for database population');
}

function getAllNestedKeys(obj, prefix = '') {
    let keys = [];
    
    for (const key in obj) {
        const fullKey = prefix ? `${prefix}.${key}` : key;
        keys.push(fullKey);
        
        if (typeof obj[key] === 'object' && obj[key] !== null && !Array.isArray(obj[key])) {
            keys = keys.concat(getAllNestedKeys(obj[key], fullKey));
        }
    }
    
    return keys;
}

function countCompleteFields(obj) {
    let count = 0;
    
    for (const key in obj) {
        const value = obj[key];
        
        if (value && value !== '' && value !== null) {
            if (Array.isArray(value)) {
                if (value.length > 0) count++;
            } else if (typeof value === 'object') {
                count += countCompleteFields(value);
            } else {
                count++;
            }
        }
    }
    
    return count;
}

async function runComparison() {
    console.log('🔍 JSON Format Comparison: Basic vs Schema');
    console.log('Testing on Counter-Strike 2 Steam page\n');
    
    // Test 1: Basic JSON format
    const basicResult = await testBasicJSONFormat();
    
    // Rate limiting pause
    await new Promise(resolve => setTimeout(resolve, 5000));
    
    // Test 2: Schema JSON format
    const schemaResult = await testSchemaJSONFormat();
    
    // Rate limiting pause
    await new Promise(resolve => setTimeout(resolve, 5000));
    
    // Test 3: Prompt variations
    console.log('\n' + '='.repeat(60));
    await testPromptVariations();
    
    // Compare results
    compareResults(basicResult, schemaResult);
    
    console.log('\n✨ Comparison complete!');
}

runComparison();