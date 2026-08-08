import json
from cartoonmind.config import settings

print("=== RESOLVED PYDANTIC SETTINGS AT RUNTIME ===")
settings_dict = settings.model_dump()

for key, val in settings_dict.items():
    # Mask sensitive keys
    masked_val = "***" if "API_KEY" in key or "PASSWORD" in key else val
    print(f"  {key:<25} = {repr(masked_val):<45} (Type: {type(val).__name__})")

print("\n=== VERIFYING ENV VAR CONSUMPTION & TYPING ===")
expected_types = {
    "APP_NAME": str,
    "APP_ENV": str,
    "DEBUG": bool,
    "HOST": str,
    "PORT": int,
    "DATABASE_URL": str,
    "REDIS_URL": str,
    "CHROMA_PATH": str,
    "GOOGLE_API_KEY": str,
    "GEMINI_MODEL": str,
    "EMBEDDING_MODEL": str,
    "ENABLE_MOCK_LLM": bool,
    "TOP_K": int,
    "CHUNK_SIZE": int,
    "CHUNK_OVERLAP": int,
    "HYBRID_ALPHA": float,
    "TEMPERATURE": float,
    "ENABLE_MEMORY": bool,
    "ENABLE_GUARDRAILS": bool,
    "ENABLE_EVALUATION": bool,
    "HEALTH_POLL_INTERVAL": int,
    "HEALTH_FAILURE_THRESHOLD": int,
    "HEALTH_TIMEOUT_MS": int,
    "HEALTH_CACHE_TTL": int,
    "LOG_LEVEL": str,
}

mismatches = []
for field_name, expected_type in expected_types.items():
    actual_val = getattr(settings, field_name, None)
    if actual_val is None:
        mismatches.append(f"MISSING: {field_name}")
    elif not isinstance(actual_val, expected_type):
        mismatches.append(f"TYPE MISMATCH: {field_name} (Expected {expected_type.__name__}, got {type(actual_val).__name__})")

if mismatches:
    print("Mismatches found:", mismatches)
else:
    print("  [OK] All 25 Pydantic settings fields present and matched expected types!")
