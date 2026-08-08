import os
import re

config_fields = [
    "APP_NAME", "APP_ENV", "DEBUG", "HOST", "PORT",
    "DATABASE_URL", "REDIS_URL", "CHROMA_PATH",
    "GOOGLE_API_KEY", "GEMINI_MODEL", "EMBEDDING_MODEL", "ENABLE_MOCK_LLM",
    "TOP_K", "CHUNK_SIZE", "CHUNK_OVERLAP", "HYBRID_ALPHA",
    "TEMPERATURE", "ENABLE_MEMORY", "ENABLE_GUARDRAILS", "ENABLE_EVALUATION",
    "HEALTH_POLL_INTERVAL", "HEALTH_FAILURE_THRESHOLD", "HEALTH_TIMEOUT_MS", "HEALTH_CACHE_TTL",
    "LOG_LEVEL"
]

print("=== SETTINGS FIELDS USAGE SEARCH ===")
usage_map = {field: [] for field in config_fields}

for root, dirs, files in os.walk("./cartoonmind"):
    for file in files:
        if file.endswith(".py"):
            filepath = os.path.join(root, file)
            content = open(filepath, encoding="utf-8", errors="ignore").read()
            for field in config_fields:
                if re.search(r'\bsettings\.' + field + r'\b', content) or re.search(r'\b' + field + r'\b', content):
                    usage_map[field].append(filepath.replace("\\", "/"))

for field, locations in usage_map.items():
    loc_str = ", ".join(list(set(locations))[:3]) if locations else "UNREFERENCED (Dead Configuration)"
    print(f"  {field:<25} -> {loc_str}")
