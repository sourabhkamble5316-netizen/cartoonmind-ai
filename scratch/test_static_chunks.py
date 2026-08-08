import urllib.request
import re

url = "http://127.0.0.1:3000"
html = urllib.request.urlopen(url).read().decode("utf-8")

# Extract JS static chunk URLs
chunks = re.findall(r'src="(/_next/static/[^"]+)"', html)
print(f"Found {len(chunks)} static JS chunks in HTML output:")

for chunk in chunks:
    chunk_url = f"{url}{chunk}"
    resp = urllib.request.urlopen(chunk_url)
    print(f"  [OK] {chunk} -> HTTP {resp.status} ({len(resp.read())} bytes)")
