# Firecrawl v3.0.3 Comprehensive Test Results 🎯

## 🎉 **Major Discovery: v2 JSON Format Works Perfectly!**

### **Success Rate: 64.3% (9/14 tests)**
- **JSON Extraction: 100% success rate** ✅
- **Extract Format: 33% success rate** (broken)
- **Summary Format: 100% success rate** ✅
- **Crawling: Works with JSON** ✅

---

## ⚡ **Performance Results**

### **Speed Rankings (Steam Pages):**
1. **JSON Format (Structured)**: 1.45s ⚡
2. **Rapid Request**: 2.33s 
3. **JSON with Schema**: 2.73s
4. **Summary Format**: 2.82s
5. **Game List Extraction**: 4.44s

### **Average Performance:**
- **Duration**: 10.25s (including slow crawl operations)
- **Data Size**: 8.4KB per response
- **Rate Limit**: 11 requests/minute (hit during stress test)

---

## 📊 **Format Comparison**

| Format | Success Rate | Avg Speed | Data Quality | Use Case |
|--------|--------------|-----------|--------------|----------|
| **JSON v2** | 100% | 1.5-7s | Excellent | Structured data |
| **Extract** | 33% | N/A | N/A | Broken in v3 |
| **Summary** | 100% | 2.8s | Good | Quick insights |
| **Markdown** | 100% | ~2s | Good | Manual parsing |
| **Crawl+JSON** | 100% | 11s | Excellent | Multi-page |

---

## 🎯 **What Actually Works in v3**

### ✅ **v2 JSON Format (CONFIRMED WORKING)**
```javascript
// ✅ This works perfectly now!
const result = await app.scrape(url, {
    formats: [{
        type: "json",
        prompt: "Extract game title, price, and developer",
        schema: { // Optional but recommended
            type: "object",
            properties: {
                title: { type: "string" },
                price: { type: "string" },
                developer: { type: "string" }
            }
        }
    }]
});

console.log(result.json);
```

**Output Quality** (Counter-Strike 2):
```json
{
  "title": "Counter-Strike 2",
  "price": "Free to Play",
  "developer": "Valve",
  "publisher": "Valve",
  "releaseDate": "August 21, 2012",
  "description": "Counter-Strike 2 is a free-to-play tactical shooter...",
  "reviews": {
    "summary": "Very Positive",
    "percentage": "86%",
    "totalCount": "2,395,094"
  },
  "tags": ["FPS", "Shooter", "Multiplayer", "Competitive"],
  "systemRequirements": {
    "minimum": "OS: Windows® 10, Processor: Intel® Core™ i5...",
    "recommended": "Same as minimum for Linux/SteamOS"
  }
}
```

### ✅ **Multiple Formats Combined**
```javascript
// ✅ Get both structured data AND markdown
const result = await app.scrape(url, {
    formats: [
        "markdown",
        {
            type: "json",
            prompt: "Extract structured game data"
        }
    ]
});

// Access both: result.markdown AND result.json
```

### ✅ **Summary Format (New v2 Feature)**
```javascript
// ✅ AI-generated summaries work great
const result = await app.scrape(url, {
    formats: ["summary"]
});

console.log(result.summary);
// "Counter-Strike 2 is a free tactical shooter developed by Valve..."
```

### ✅ **Crawl with JSON Extraction**
```javascript
// ✅ Multi-page crawling with structured extraction
const result = await app.crawl(url, {
    limit: 3,
    scrapeOptions: {
        formats: [{
            type: "json",
            prompt: "Extract game title and price"
        }]
    }
});
```

---

## ❌ **What's Still Broken**

### **Extract Format**
```javascript
// ❌ Still broken in v3
const result = await app.scrape(url, {
    formats: ["extract"],
    extract: { prompt: "..." }
});
// Error: Bad Request
```

### **Rate Limiting**
- **Limit**: 11 requests/minute on free tier
- **Hits quickly** during stress testing
- **Solution**: Add delays between requests

---

## 🏆 **Best Practices for Steam Scraping**

### **1. Real-time Agent Queries (Speed Priority)**
```javascript
// Fastest approach - 1.45s
const result = await app.scrape(url, {
    formats: [{
        type: "json",
        prompt: "Extract title, price, developer quickly"
    }]
});
```

### **2. Database Population (Quality Priority)**
```javascript
// Comprehensive data - 2.73s
const result = await app.scrape(url, {
    formats: [{
        type: "json",
        prompt: "Extract complete game information including reviews, tags, system requirements",
        schema: comprehensiveGameSchema
    }]
});
```

### **3. Game List Processing**
```javascript
// List extraction - 4.44s
const result = await app.scrape(searchUrl, {
    formats: [{
        type: "json",
        prompt: "Extract first 10 games with titles, prices, URLs",
        schema: gameListSchema
    }]
});
```

### **4. Bulk Operations**
```javascript
// Multi-page crawling - 11s for 3 pages
const result = await app.crawl(url, {
    limit: 10,
    scrapeOptions: {
        formats: [{ type: "json", prompt: "..." }]
    }
});
```

---

## 📈 **Performance Optimizations**

### **Speed Hierarchy:**
1. **JSON with simple prompt**: 1.45s ⚡
2. **JSON with schema**: 2.73s 
3. **Summary format**: 2.82s
4. **Game list extraction**: 4.44s
5. **Combined formats**: 7.12s
6. **Crawling**: 11s+ (multi-page)

### **Rate Limiting Strategy:**
```javascript
// Add delays to avoid rate limits
await new Promise(resolve => setTimeout(resolve, 6000)); // 6s between requests
```

---

## 💡 **Final Recommendations**

### **For Production Steam Scraping:**

1. **✅ Use v2 JSON format** - It works perfectly in v3.0.3
2. **✅ Always include prompts** - Required for v2 format
3. **✅ Use schemas** - Better structure and validation
4. **✅ Combine formats** - Get both JSON + markdown when needed
5. **⚠️ Respect rate limits** - 11 req/min, add 6s delays
6. **❌ Avoid Extract format** - Currently broken

### **Architecture Recommendation:**

```javascript
// Production-ready Steam scraper
class SteamScraper {
    async scrapeGame(url) {
        return await app.scrape(url, {
            formats: [{
                type: "json",
                prompt: "Extract comprehensive Steam game data",
                schema: this.gameSchema
            }]
        });
    }
    
    async scrapeGameList(searchUrl) {
        return await app.scrape(searchUrl, {
            formats: [{
                type: "json", 
                prompt: "Extract game list with titles, prices, URLs",
                schema: this.gameListSchema
            }]
        });
    }
}
```

**The v2 JSON format in Firecrawl v3.0.3 is production-ready for Steam scraping!** 🎉