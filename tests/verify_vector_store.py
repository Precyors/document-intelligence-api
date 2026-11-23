from app.services import vector_store
from app.db.database import get_all_document_chunks

document_id = "71251d8c-492e-46a6-8b4d-c2e5f1190959"

vector_store.load_index()

print("Total FAISS vectors:", vector_store.index.ntotal)
print("Total metadata entries:", len(vector_store.vector_metadata))

matches = [
    item for item in vector_store.vector_metadata
    if item["document_id"] == document_id
]

print("New document chunks in FAISS:", len(matches))


# Compare FAISS with SQLite
stored_chunks = get_all_document_chunks()

print("Total chunks in SQLite:", len(stored_chunks))