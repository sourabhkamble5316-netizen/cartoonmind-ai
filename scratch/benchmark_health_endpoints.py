import urllib.request
import time
import math

endpoints = {
    "live": "http://localhost:8000/live",
    "ready": "http://localhost:8000/ready",
    "health": "http://localhost:8000/health",
}

results = {}

for name, url in endpoints.items():
    print(f"\n==========================================")
    print(f"BENCHMARKING 100 REQUESTS: GET /{name}")
    print(f"==========================================")
    latencies = []
    status_codes = {}
    
    for i in range(1, 101):
        start = time.time()
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req) as resp:
                elapsed = (time.time() - start) * 1000
                code = resp.status
                latencies.append(elapsed)
                status_codes[code] = status_codes.get(code, 0) + 1
        except Exception as e:
            elapsed = (time.time() - start) * 1000
            code = getattr(e, 'code', 500)
            status_codes[code] = status_codes.get(code, 0) + 1
            
    latencies.sort()
    count = len(latencies)
    min_val = latencies[0]
    max_val = latencies[-1]
    avg_val = sum(latencies) / count
    median_val = latencies[count // 2]
    p95_val = latencies[int(count * 0.95)]
    p99_val = latencies[int(count * 0.99)]
    variance = sum((x - avg_val) ** 2 for x in latencies) / count
    stddev_val = math.sqrt(variance)
    
    results[name] = {
        "status_codes": status_codes,
        "min": min_val,
        "max": max_val,
        "avg": avg_val,
        "median": median_val,
        "p95": p95_val,
        "p99": p99_val,
        "stddev": stddev_val,
    }
    
    print(f"Status Codes: {status_codes}")
    print(f"Min Latency:    {min_val:.2f} ms")
    print(f"Max Latency:    {max_val:.2f} ms")
    print(f"Avg Latency:    {avg_val:.2f} ms")
    print(f"Median Latency: {median_val:.2f} ms")
    print(f"P95 Latency:    {p95_val:.2f} ms")
    print(f"P99 Latency:    {p99_val:.2f} ms")
    print(f"Std Deviation:  {stddev_val:.2f} ms")

print("\n\n==========================================")
print("FINAL BENCHMARK COMPARISON MATRIX")
print("==========================================")
print(f"{'Endpoint':<10} | {'Min (ms)':<10} | {'Max (ms)':<10} | {'Avg (ms)':<10} | {'P95 (ms)':<10} | {'StdDev':<10}")
print("-" * 65)
for name, data in results.items():
    print(f"{name:<10} | {data['min']:<10.2f} | {data['max']:<10.2f} | {data['avg']:<10.2f} | {data['p95']:<10.2f} | {data['stddev']:<10.2f}")
