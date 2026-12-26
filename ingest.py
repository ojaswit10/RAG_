from pathlib import Path
import chromadb

client = chromadb.PersistentClient(path="chroma_db")   # saved to disk, like a small local DB
collection = client.get_or_create_collection(
    name="runbooks",
    configuration={"hnsw": {"space": "cosine"}},       # compare by cosine, as in embed_test.py
)

for file in Path("runbooks").glob("*.md"):
    collection.upsert(                                 # insert, or update if the id exists
        ids=[file.stem],                               # "oomkilled.md" -> "oomkilled"
        documents=[file.read_text(encoding="utf-8")],  # Chroma embeds this for us
    )

print("stored:", collection.count())