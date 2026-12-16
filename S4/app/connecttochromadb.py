import chromadb

# Persistent client (data saved to disk)
client = chromadb.PersistentClient(path="./chroma_db")

collections = client.list_collections()
for col in collections:
    print(f"Collection: {col.name}, Count: {col.count()}")

client = chromadb.PersistentClient(path="./chroma_db")
for col in client.list_collections():
    print(f"\n=== {col.name} ({col.count()} items) ===")
    print(col.peek())