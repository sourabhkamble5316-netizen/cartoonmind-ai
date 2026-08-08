import urllib.request
import json

BASE_URL = "http://127.0.0.1:8000/api/v1"

video_id = "dQw4w9WgXcQ"
print(f"=== INSPECTING TRANSCRIPT CHUNKS FOR VIDEO '{video_id}' ===")

req = urllib.request.Request(f"{BASE_URL}/videos/{video_id}/transcript")
with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode('utf-8')).get("data", {})
    chunks = data.get("chunks", [])
    print(f"Found {len(chunks)} chunks in PostgreSQL:")
    for idx, c in enumerate(chunks, 1):
        txt = c.get('text', '').encode('ascii', 'ignore').decode('ascii')
        print(f"  Chunk #{idx} [{c.get('start_seconds')}s - {c.get('end_seconds')}s]: '{txt[:100]}...'")
