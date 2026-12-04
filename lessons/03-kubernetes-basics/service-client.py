"""Send separate HTTP requests to the Service from inside its namespace."""

import json
import time
import urllib.error
import urllib.request
from collections import Counter

instances = Counter()
failures = 0

for number in range(1, 13):
    try:
        with urllib.request.urlopen("http://tfg-hello/", timeout=3) as response:
            result = json.load(response)
        instances[result["instance"]] += 1
        print(f"Request {number}: {result['instance']}", flush=True)
    except (urllib.error.URLError, TimeoutError) as error:
        failures += 1
        print(f"Request {number}: failed ({error})", flush=True)
    time.sleep(0.3)

print(f"Responses by instance: {dict(instances)}")
print(f"Failed requests: {failures}")
raise SystemExit(1 if failures else 0)
