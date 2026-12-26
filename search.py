import chromadb

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_collection("runbooks")

def search(question, k=2):                             # k = how many results to return
    result = collection.query(query_texts=[question], n_results=k)
    return list(zip(result["ids"][0], result["distances"][0]))

questions = [
    "my container keeps getting killed for using too much RAM",
    "kubernetes can't download my image",
    "pod is stuck and no node will take it",
    "app dies right after starting, DATABASE_URL is missing",
]
for q in questions:
    print("\n" + q)
    for name, distance in search(q):
        print("  ", round(distance, 2), name)