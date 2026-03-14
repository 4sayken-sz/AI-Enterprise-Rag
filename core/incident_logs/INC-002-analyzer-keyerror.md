Incident Report: INC-002 (PayloadAnalyzer KeyError on Malformed Response)

Date: 2023-11-05
Status: Resolved
Component: core/target_system/analyzer.py

Issue Description

The PayloadAnalyzer crashed while running the test_xss method against an older API endpoint. The endpoint returned a malformed HTTP response that did not include standard headers. The code attempted to directly access the Content-Type header using dictionary bracket notation, resulting in a KeyError.

Slack Trace

@sec_charlie (02:30 PM): The scanner died midway through the legacy API sweep. KeyError: 'Content-Type'.
@dev_alice (02:35 PM): Let me guess, analyzer.py?
@sec_charlie (02:36 PM): Yep. Line 22 in test_xss. It looks like the target server drops the connection weirdly or sends a non-compliant HTTP response without headers.
@dev_alice (02:45 PM): I'll patch it to use .get() with a fallback instead of direct bracket access.

Traceback

Traceback (most recent call last):
  File "main.py", line 28, in <module>
    run_scanner("[http://legacy-api.internal](http://legacy-api.internal)")
  File "main.py", line 20, in run_scanner
    is_vulnerable_xss = analyzer.test_xss(link)
  File "/core/target_system/analyzer.py", line 22, in test_xss
    content_type = headers['Content-Type']
KeyError: 'Content-Type'


Resolution & Fix

Refactored the header parsing logic in PayloadAnalyzer.test_xss to safely extract headers using the .get() method, providing an empty string as a default fallback.

Code Changed:

# Old code:
# content_type = headers['Content-Type']

# New code:
headers = dict(response.info())
content_type = headers.get('Content-Type', '')
