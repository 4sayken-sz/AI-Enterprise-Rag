import urllib.request
import re
from urllib.parse import urljoin, urlparse

class WebCrawler:
    """
    A simple web crawler designed to extract links from a given URL.
    """
    def __init__(self, base_url):
        self.base_url = base_url
        self.domain = urlparse(base_url).netloc
        # INC-001 Fix: Added visited_urls to prevent infinite recursion
        self.visited_urls = set()

    def extract_links(self, url):
        """
        Fetches the URL and extracts all href attributes.
        """
        if url in self.visited_urls:
            return []
            
        self.visited_urls.add(url)
        extracted = []
        
        try:
            # Mocking a request
            req = urllib.request.Request(url, headers={'User-Agent': 'MockScanner/1.0'})
            with urllib.request.urlopen(req, timeout=5) as response:
                html = response.read().decode('utf-8')
                
            # Simple regex to find hrefs (mock implementation)
            links = re.findall(r'href=[\'"]?([^\'" >]+)', html)
            
            for link in links:
                full_url = urljoin(url, link)
                if self.domain in full_url:
                    extracted.append(full_url)
                    
            return extracted
            
        except Exception as e:
            print(f"Error crawling {url}: {e}")
            return []