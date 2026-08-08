import json
import urllib.request
import urllib.parse
import time

BASE_URL = "http://localhost:8000"

def test_endpoint(name, method, url, payload=None):
    print(f"\n--- Testing {name}: {method} {url} ---")
    headers = {"Content-Type": "application/json"}
    data = json.dumps(payload).encode("utf-8") if payload else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    
    start = time.time()
    try:
        with urllib.request.urlopen(req) as resp:
            elapsed = time.time() - start
            body = resp.read().decode("utf-8")
            status = resp.status
            print(f"Status: {status} ({elapsed:.3f}s)")
            try:
                parsed = json.loads(body)
                print("Response summary:", json.dumps(parsed, indent=2)[:300] + "...")
            except Exception:
                print("Raw response:", body[:200])
            return True, status, body
    except urllib.error.HTTPError as e:
        elapsed = time.time() - start
        err_body = e.read().decode("utf-8")
        print(f"FAILED Status: {e.code} ({elapsed:.3f}s) - Error: {err_body[:300]}")
        return False, e.code, err_body
    except Exception as e:
        print(f"FAILED Error: {e}")
        return False, 500, str(e)

def run_all_tests():
    results = {}
    
    # 1. GET /live
    ok, status, _ = test_endpoint("Live Health Probe", "GET", f"{BASE_URL}/live")
    results["GET /live"] = ok
    
    # 2. GET /ready
    ok, status, _ = test_endpoint("Ready Health Probe", "GET", f"{BASE_URL}/ready")
    results["GET /ready"] = ok

    # 3. GET /health
    ok, status, _ = test_endpoint("Full System Health Probe", "GET", f"{BASE_URL}/health")
    results["GET /health"] = ok

    # 4. GET /docs
    ok, status, _ = test_endpoint("OpenAPI Swagger Docs", "GET", f"{BASE_URL}/docs")
    results["GET /docs"] = ok

    # 5. YouTube Search Endpoint
    ok, status, body = test_endpoint("YouTube Search Endpoint", "GET", f"{BASE_URL}/api/v1/youtube/search?q=Mickey+Mouse")
    results["GET /api/v1/youtube/search"] = ok
    
    # Extract video_id from search results if available
    video_id = "REHJ1lz_HLQ"
    try:
        parsed = json.loads(body)
        items = parsed.get("data", {}).get("items", [])
        if items:
            video_id = items[0].get("video_id", video_id)
    except Exception:
        pass

    # 6. Ingest Endpoint
    ok, status, body = test_endpoint("Transcript Ingest Endpoint", "POST", f"{BASE_URL}/api/v1/ingest", {"youtube_url": video_id})
    results["POST /api/v1/ingest"] = ok
    
    job_id = "test_job_123"
    try:
        parsed = json.loads(body)
        job_id = parsed.get("data", {}).get("job_id", job_id)
    except Exception:
        pass

    # 7. Jobs Endpoint
    ok, status, _ = test_endpoint("Ingestion Job Status", "GET", f"{BASE_URL}/api/v1/jobs/{job_id}")
    results["GET /api/v1/jobs/{job_id}"] = ok

    # 8. Videos Endpoint
    ok, status, _ = test_endpoint("Videos Catalog List", "GET", f"{BASE_URL}/api/v1/videos")
    results["GET /api/v1/videos"] = ok

    # 9. Recommendations Endpoint
    ok, status, _ = test_endpoint("Recommendations Endpoint", "GET", f"{BASE_URL}/api/v1/videos/{video_id}/recommendations")
    results["GET /api/v1/videos/{video_id}/recommendations"] = ok

    # 10. Admin Stats Endpoint
    ok, status, _ = test_endpoint("Admin System Stats", "GET", f"{BASE_URL}/ready")
    results["GET /ready"] = ok

    # 11. Chat Endpoint
    chat_payload = {
        "query": "What is Steamboat Willie?",
        "video_id": video_id,
        "history": []
    }
    ok, status, body = test_endpoint("LangGraph RAG Chat Endpoint", "POST", f"{BASE_URL}/api/v1/chat", chat_payload)
    results["POST /api/v1/chat"] = ok

    print("\n================ FINAL API TEST SUMMARY ================")
    all_passed = True
    for ep, status in results.items():
        symbol = "[PASS]" if status else "[FAIL]"
        print(f"{symbol} : {ep}")
        if not status:
            all_passed = False
    print("========================================================\n")
    return all_passed

if __name__ == "__main__":
    run_all_tests()
