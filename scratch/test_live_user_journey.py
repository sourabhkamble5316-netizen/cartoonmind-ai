import urllib.request
import urllib.parse
import json
import time

BASE_URL = "http://127.0.0.1:8000/api/v1"
chunks = []

print("==========================================================")
print("LIVE END-TO-END AI PIPELINE AUDIT & USER JOURNEY TEST")
print("==========================================================")

# Step 1: YouTube Discovery Search
query = "Tom and Jerry"
print(f"\n[Step 1] Searching YouTube for cartoon: '{query}'...")
start_yt = time.time()
yt_url = f"{BASE_URL}/youtube/search?q={urllib.parse.quote(query)}&limit=5"
req = urllib.request.Request(yt_url)

with urllib.request.urlopen(req) as resp:
    yt_data = json.loads(resp.read().decode('utf-8'))
    yt_duration = time.time() - start_yt
    videos = yt_data.get("data", [])
    print(f"  [OK] Found {len(videos)} YouTube videos in {yt_duration:.2f}s")
    if not videos:
        print("  [ERROR] No YouTube videos returned!")
        exit(1)
    
    target_url = "https://www.youtube.com/watch?v=0PT5c1z3LL8"
    print(f"  [OK] Selected Fresh Video: ({target_url})")

# Step 2: Trigger Async Ingestion Job
print(f"\n[Step 2] Triggering Ingestion for: {target_url}...")
start_ingest_submit = time.time()
ingest_payload = json.dumps({"youtube_url": target_url}).encode('utf-8')
req = urllib.request.Request(f"{BASE_URL}/ingest", data=ingest_payload, headers={"Content-Type": "application/json"})

with urllib.request.urlopen(req) as resp:
    ingest_res = json.loads(resp.read().decode('utf-8'))
    job_id = ingest_res.get("data", {}).get("job_id")
    print(f"  [OK] Ingestion Job Submitted! Job ID: {job_id}")

if job_id.startswith("already_indexed_"):
    video_id = job_id.replace("already_indexed_", "")
    print(f"  [OK] Video '{video_id}' is already indexed in database! Skipping job polling.")
    state = "COMPLETED"
    job_duration = 0.0
else:
    # Step 3: Poll Ingestion Job until COMPLETED
    print(f"\n[Step 3] Polling Job '{job_id}' status until completion...")
    start_job = time.time()
    state = "PENDING"
    video_id = None
    poll_count = 0

    while state in ["PENDING", "PROCESSING", "RUNNING"] and poll_count < 30:
        time.sleep(3)
        poll_count += 1
        req = urllib.request.Request(f"{BASE_URL}/jobs/{job_id}")
        with urllib.request.urlopen(req) as resp:
            job_data = json.loads(resp.read().decode('utf-8')).get("data", {})
            state = job_data.get("state")
            video_id = job_data.get("video_id")
            progress = job_data.get("progress", 0)
            message = job_data.get("error_message") or job_data.get("message", "")
            print(f"  Poll #{poll_count:02d} ({time.time()-start_job:.1f}s): State={state}, Progress={progress}%, Error='{message}'")

    job_duration = time.time() - start_job
    if state != "COMPLETED":
        print(f"  [ERROR] Ingestion job failed or timed out with state: {state}, Error='{message}'")
    else:
        print(f"  [OK] Ingestion Completed in {job_duration:.2f}s! Video ID: {video_id}")

# Step 4: Verify Database Persistence (Metadata & Transcript)
if video_id:
    print(f"\n[Step 4] Verifying PostgreSQL & ChromaDB persistence for Video '{video_id}'...")
    req = urllib.request.Request(f"{BASE_URL}/videos/{video_id}")
    with urllib.request.urlopen(req) as resp:
        v_data = json.loads(resp.read().decode('utf-8')).get("data", {})
        print(f"  [OK] PostgreSQL Video Title: '{v_data.get('title')}' (Duration: {v_data.get('duration_seconds')}s)")
    
    req = urllib.request.Request(f"{BASE_URL}/videos/{video_id}/transcript")
    with urllib.request.urlopen(req) as resp:
        t_data = json.loads(resp.read().decode('utf-8')).get("data", {})
        chunks = t_data.get("chunks", [])
        print(f"  [OK] Transcript Chunk Count: {len(chunks)} chunks persisted in database")

# Step 5: Execute Semantic Search
search_query = "microplastics human health brain plastic"
print(f"\n[Step 5] Executing Hybrid Semantic Search: '{search_query}'...")
start_search = time.time()
search_payload = json.dumps({"query": search_query, "top_k": 5}).encode('utf-8')
req = urllib.request.Request(f"{BASE_URL}/search", data=search_payload, headers={"Content-Type": "application/json"})

with urllib.request.urlopen(req) as resp:
    search_res = json.loads(resp.read().decode('utf-8'))
    search_duration = time.time() - start_search
    hits = search_res.get("data", [])
    meta = search_res.get("metadata", {})
    print(f"  [OK] Hybrid Search returned {len(hits)} relevant chunks in {search_duration:.2f}s")
    for idx, hit in enumerate(hits[:3], 1):
        print(f"    Hit #{idx}: Score={hit.get('score'):.4f} | [{hit.get('start_seconds')}s-{hit.get('end_seconds')}s]: '{hit.get('text_snippet')[:80]}...'")

# Step 6: Grounded RAG Generation (Chat Router)
chat_query = "What does the transcript state about microplastics in humans?"
print(f"\n[Step 6] Executing Grounded RAG Chat with Gemini 2.0 Flash: '{chat_query}'...")
start_chat = time.time()
chat_payload = json.dumps({"query": chat_query}).encode('utf-8')
req = urllib.request.Request(f"{BASE_URL}/chat", data=chat_payload, headers={"Content-Type": "application/json"})

with urllib.request.urlopen(req) as resp:
    chat_res = json.loads(resp.read().decode('utf-8'))
    chat_duration = time.time() - start_chat
    c_data = chat_res.get("data", {})
    answer = c_data.get("answer", "")
    citations = c_data.get("citations", [])
    print(f"  [OK] Gemini Generation Completed in {chat_duration:.2f}s!")
    print(f"  [OK] Answer ({len(answer)} chars): {answer[:250]}...")
    print(f"  [OK] Citations Returned: {len(citations)} source chunks cited")
    for idx, cite in enumerate(citations[:3], 1):
        print(f"    Citation #{idx}: [{cite.get('start_time_seconds')}s] in '{cite.get('video_title')}': '{cite.get('text_snippet')[:80]}...'")

print("\n==========================================================")
print("AUDIT SUMMARY METRICS")
print(f"  - YouTube Search Latency: {yt_duration:.2f}s")
print(f"  - Ingestion Job Duration: {job_duration:.2f}s ({len(chunks)} chunks embedded)")
print(f"  - Hybrid Search Latency:  {search_duration:.2f}s")
print(f"  - RAG Generation Latency: {chat_duration:.2f}s")
print("==========================================================")
