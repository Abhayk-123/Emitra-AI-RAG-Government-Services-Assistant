from firecrawl import FirecrawlApp
from app.core.config import settings

def scrape_government_portal(url: str):
    """
    Professional-grade scraping that bypasses bot detection 
    and returns clean Markdown for the LLM.
    """
    app = FirecrawlApp(api_key=settings.FIRECRAWL_API_KEY)
    
    # We request 'markdown' because LLMs understand it better than raw HTML
    scrape_result = app.scrape_url(url, params={'formats': ['markdown']})
    
    if scrape_result and 'markdown' in scrape_result:
        return scrape_result['markdown']
    return "Failed to retrieve content."