import asyncio
import chromadb

async def test_search():
    client = chromadb.HttpClient(host="localhost", port=8005)
    print("=== REMOTE CONTAINER CHROMA COLLECTIONS ===")
    collections = client.list_collections()
    print("Collections:", [c.name for c in collections])
    
    for col in collections:
        count = col.count()
        print(f"Collection '{col.name}': {count} items")
        if count > 0:
            peek = col.peek(limit=5)
            print("  IDs:", peek.get("ids"))
            print("  Metadatas:", peek.get("metadatas"))

if __name__ == "__main__":
    asyncio.run(test_search())
