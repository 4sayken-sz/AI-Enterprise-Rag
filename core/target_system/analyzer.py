import urllib.request
import urllib.parse

class PayloadAnalyzer:
    """
    Analyzes web endpoints for common vulnerabilities like XSS and SQLi.
    """
    def __init__(self):
        self.timeout = 5

    def test_xss(self, url, payload="<script>alert(1)</script>"):
        """
        Injects an XSS payload into the URL and checks the response.
        """
        test_url = f"{url}?q={urllib.parse.quote(payload)}"
        try:
            req = urllib.request.Request(test_url, headers={'User-Agent': 'MockScanner/1.0'})
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                html = response.read().decode('utf-8')
                # INC-002 Fix: safely get headers to avoid KeyError on malformed responses
                headers = dict(response.info())
                content_type = headers.get('Content-Type', '')
                
                if payload in html and 'text/html' in content_type:
                    return True
            return False
        except Exception as e:
            print(f"XSS test failed on {url}: {e}")
            return False

    def test_sqli(self, url, params=None):
        """
        Injects SQLi payloads into provided parameters.
        """
        if not params:
            return False
            
        payload = "' OR '1'='1"
        # Mock logic for SQLi testing
        print(f"Testing SQLi on {url} with payload: {payload}")
        return False # Safe by default for mock