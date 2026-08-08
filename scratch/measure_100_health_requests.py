import urllib.request
import time

url = "http://localhost:8000/api/v1/health"
latencies = []
status_codes = {}

print("=== MEASURING 100 CONSECUTIVE HEALTH REQUESTS ===")

for i in range(1, 101):
    start = time.time()
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as resp:
            elapsed = (time.time() - start) * 1000
            code = resp.status
            latencies.append(elapsed)
            status_codes[code] = status_codes.get(code, 0) + 1
            if i % 10 == 0 or i == 1:
                print(f"Request #{i:03d}: HTTP {code} in {elapsed:.2f}ms")
    except Exception as e:
        elapsed = (time.time() - start) * 1000
        code = getattr(e, 'code', 500)
        status_codes[code] = status_codes.get(code, 0) + 1
        print(f"Request #{i:03d}: FAILED HTTP {code} in {elapsed:.2f}ms - {e}")

min_lat = min(latencies) if latencies else 0
max_lat = max(latencies) if latencies else 0
avg_lat = sum(latencies) / len(latencies) if latencies else 0

print("\n=== LATENCY BENCHMARK SUMMARY ===")
print(f"Total Requests: {len(latencies)} / 100")
print(f"Status Code Breakdown: {status_codes}")
print(f"Min Latency: {min_lat:.2f}ms")
print(f"Max Latency: {max_lat:.2f}ms")
print(f"Avg Latency: {avg_lat:.2f}ms")
print("====================================")
