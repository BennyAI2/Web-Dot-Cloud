import aiohttp
import asyncio
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time
from . import database

# Set of visited URLs to avoid processing the same page multiple times in one run
# Note: For a persistent globally aware crawler, we might check DB, 
# but for "scan more" keeping a local set for the session or re-checking DB is good.
# checking DB is safer for "Scan More" to avoid re-crawling what's already there deeply.

async def fetch(session, url):
    try:
        async with session.get(url, timeout=10) as response:
            if response.status == 200 and 'text/html' in response.headers.get('Content-Type', ''):
                return await response.text(), url
    except Exception as e:
        # print(f"Error fetching {url}: {e}")
        pass
    return None, url

def extract_links(html, base_url):
    soup = BeautifulSoup(html, 'html.parser')
    links = set()
    title = soup.title.string if soup.title else base_url
    
    for a_tag in soup.find_all('a', href=True):
        href = a_tag['href']
        full_url = urljoin(base_url, href)
        parsed = urlparse(full_url)
        
        # Filter: only http/https
        if parsed.scheme in ('http', 'https'):
            # Optional: remove fragments to avoid duplicates
            clean_url = full_url.split('#')[0]
            links.add(clean_url)
            
    return title, links

async def crawl(start_urls, duration_seconds):
    """
    Crawls from specific start_urls for a specific duration.
    """
    start_time = time.time()
    queue = asyncio.Queue()
    
    # Check if start_urls is a list or single string
    if isinstance(start_urls, str):
        start_urls = [start_urls]
        
    for url in start_urls:
        await database.set_source(url)
        await queue.put(url)
        
    visited = set()     # Track visited in this run to avoid loops
    
    # We maintain a connection pool
    async with aiohttp.ClientSession() as session:
        while not queue.empty():
            # Check timer
            if time.time() - start_time > duration_seconds:
                print("Time limit reached. Stopping crawl.")
                break
            
            current_url = await queue.get()
            
            if current_url in visited:
                queue.task_done()
                continue
            
            visited.add(current_url)
            
            # Fetch
            html, url = await fetch(session, current_url)
            
            if html:
                title, links = extract_links(html, url)
                
                # Store Node
                await database.add_node(url, title)
                
                # Store Edges and queue new links
                for link in links:
                    await database.add_edge(url, link)
                    if link not in visited:
                        await queue.put(link)
            
            queue.task_done()
            # Small delay to be polite? or just go fast as per "performance"
            # user wants scraping, let's keep it reasonably fast but async allows concurrency
            
    return {"visited_count": len(visited), "message": "Crawl completed or timed out"}
