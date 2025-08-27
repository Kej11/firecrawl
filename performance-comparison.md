# Firecrawl Performance Comparison: Python vs Node.js

## Test Results Summary

### 🟢 Node.js SDK Performance
- **Success Rate:** 83% (5/6 tests passed)
- **Total Time:** 35.82s
- **Average Time:** 5.97s per operation
- **Working Features:**
  - ✅ Basic Scrape (5.1s)
  - ✅ Extract with LLM (3.9s)
  - ✅ Summary Format (3.9s)
  - ✅ Batch Scrape (11.4s)
  - ✅ Crawl (11.5s)
  - ❌ JSON Extraction with Schema

### 🐍 Python SDK Performance
- **Success Rate:** 40% (2/5 tests passed)
- **Total Time:** 5.44s (only for successful tests)
- **Average Time:** 1.09s per operation
- **Working Features:**
  - ✅ Basic Scrape (0.8s)
  - ✅ Extract Endpoint (4.6s)
  - ❌ JSON Extraction with Schema
  - ❌ Crawl
  - ❌ Batch Scrape

## Performance Analysis

### Speed Comparison (Where Both Work)

| Feature | Python | Node.js | Winner |
|---------|--------|---------|--------|
| Basic Scrape | 0.8s | 5.1s | Python (6.4x faster) |
| Extract API | 4.6s | 3.9s | Node.js (1.2x faster) |
| Markdown Size | 43,494 chars | 43,535 chars | Equal |
| HTML Size | 207,855 chars | 207,896 chars | Equal |

### Key Findings

1. **Python is MUCH faster for basic scraping** (0.8s vs 5.1s)
   - The Python SDK appears to have less overhead for simple operations
   - Returns Document objects that are lightweight

2. **Node.js has better feature support** (83% vs 40% success rate)
   - Crawling works in Node.js but fails in Python
   - Batch scraping works in Node.js but fails in Python
   - Summary format available in Node.js

3. **Both struggle with JSON schema extraction**
   - Parameter naming issues in both SDKs
   - Documentation doesn't match actual API

4. **Data quality is identical**
   - Same content length extracted
   - Same number of links found

## Recommendations for Steam Scraping

### Use Node.js SDK if you need:
- **Crawling** multiple pages (works reliably)
- **Batch processing** multiple URLs
- **Summary generation** for quick insights
- **Better API stability** and feature completeness

### Use Python SDK if you need:
- **Fastest possible scraping** for individual pages
- **Lower latency** for real-time queries
- **Minimal overhead** for simple operations

### Hybrid Approach (Recommended):
```javascript
// Node.js for complex operations
const crawlResults = await app.crawlUrl(url, { limit: 10 });
const batchResults = await app.batchScrapeUrls(urls);
```

```python
# Python for fast single-page scraping
result = app.scrape(url, formats=['markdown'])
# 6x faster than Node.js!
```

## API Compatibility Issues

### Both SDKs have problems:
1. **JSON Schema extraction** - Parameter names don't match docs
2. **Async operations** - Different parameter names than documented
3. **Response objects** - Not dictionaries as expected

### Node.js SDK Issues:
- `jsonSchema` parameter not recognized
- Must use `extract` format with separate options

### Python SDK Issues:
- No working JSON schema parameter
- `async_mode` and `wait_until_done` not recognized
- BatchScrapeJob object handling broken

## Final Verdict

**For Steam scraping specifically:**

1. **Use Node.js** as primary SDK (better feature support)
2. **Consider Python** for high-frequency single-page scraping
3. **Both extract identical content** quality
4. **Node.js is more reliable** for production use
5. **Python is faster** but less stable

## Cost Implications

Given the speed differences:
- Python: ~0.8s per page = 4,500 pages/hour
- Node.js: ~5.1s per page = 706 pages/hour

**Python could be 6x more cost-effective for simple scraping tasks**