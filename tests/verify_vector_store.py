from app.services import vector_store
from app.db.database import get_all_document_chunks
from app.services.document_service import remove_document
from app.services.vector_store import load_index, index,vector_metadata, rebuild_index,save_index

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


# Test document deletion

document_id = "71251d8c-492e-46a6-8b4d-c2e5f1190959"

print("Before deletion:")
load_index()
print("FAISS vectors:", index.ntotal)

deleted = remove_document(document_id)

print("\nDeletion successful:", deleted)

print("\nAfter deletion:")
load_index()
print("FAISS vectors:", index.ntotal)

remaining = [
    item for item in vector_metadata
    if item["document_id"] == document_id
]

print("Deleted document vectors remaining:", len(remaining))

# Rebuild FAISS
chunks = get_all_document_chunks()

print("SQLite chunks:", len(chunks))

total = rebuild_index(chunks)

save_index()

print("FAISS vectors:", total)
print("Metadata entries:", len(vector_store.vector_metadata))