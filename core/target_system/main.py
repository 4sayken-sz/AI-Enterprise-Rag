from crawler import WebCrawler
from analyzer import PayloadAnalyzer

def run_scanner(target_url):
    """
    Orchestrates the crawler and payload analyzer.
    """
    print(f"Starting scan on: {target_url}")
    
    # 1. Crawl
    crawler = WebCrawler(target_url)
    discovered_links = crawler.extract_links(target_url)
    print(f"Discovered {len(discovered_links)} internal links.")
    
    # 2. Analyze
    analyzer = PayloadAnalyzer()
    for link in discovered_links:
        print(f"Analyzing {link}...")
        
        is_vulnerable_xss = analyzer.test_xss(link)
        if is_vulnerable_xss:
            print(f"[!] XSS Vulnerability found at {link}")
            
        is_vulnerable_sqli = analyzer.test_sqli(link, params={"id": "1"})
        if is_vulnerable_sqli:
            print(f"[!] SQLi Vulnerability found at {link}")

if __name__ == "__main__":
    run_scanner("http://example.com")