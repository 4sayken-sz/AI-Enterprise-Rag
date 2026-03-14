Incident Report: INC-001 (WebCrawler Infinite Loop)

Date: 2023-10-12
Status: Resolved
Component: core/target_system/crawler.py

Issue Description

During a routine scan of client-site.com, the WebCrawler hit an infinite loop causing a memory leak and eventual crash. The target site had a calendar widget that dynamically generated "Next Month" links infinitely (e.g., /events/2023/10, /events/2023/11, etc.), and our crawler followed them recursively without tracking state.

Slack Trace

@dev_alice (10:14 AM): Hey team, the scanner container just OOM killed itself. Anyone know why?
@ops_bob (10:16 AM): Looking at the logs... it's stuck in crawler.py. Traceback shows a recursion error.
@dev_alice (10:20 AM): Ah, I see it. It's crawling a dynamic calendar. We aren't keeping track of URLs we've already seen or limiting depth.

Traceback

Traceback (most recent call last):
  File "main.py", line 25, in <module>
    run_scanner("[http://client-site.com](http://client-site.com)")
  File "main.py", line 12, in run_scanner
    discovered_links = crawler.extract_links(target_url)
  File "/core/target_system/crawler.py", line 25, in extract_links
    discovered_links.extend(self.extract_links(full_url))
  [Previous line repeated 995 more times]
RecursionError: maximum recursion depth exceeded while calling a Python object


Resolution & Fix

Implemented a visited_urls Set inside the WebCrawler class to keep track of seen endpoints and prevent processing the same URL twice.

Code Changed:

# Added to __init__
self.visited_urls = set()

# Added to extract_links
if url in self.visited_urls:
    return []
self.visited_urls.add(url)
