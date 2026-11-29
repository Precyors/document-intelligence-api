from app.services import vector_store
from app.db.database import get_all_document_chunks
from app.services.document_service import remove_document


# document_id = "71251d8c-492e-46a6-8b4d-c2e5f1190959"
# vector_store.load_index()

# print("Total FAISS vectors:", vector_store.index.ntotal)
# print("Total metadata entries:", len(vector_store.vector_metadata))

# matches = [
#     item for item in vector_store.vector_metadata
#     if item["document_id"] == document_id
# ]

# print("New document chunks in FAISS:", len(matches))


# # Compare FAISS with SQLite
# stored_chunks = get_all_document_chunks()

# print("Total chunks in SQLite:", len(stored_chunks))


# # Test document deletion

# document_id = "71251d8c-492e-46a6-8b4d-c2e5f1190959"

# print("Before deletion:")
# vector_store.load_index()
# print("FAISS vectors:", vector_store.index.ntotal)

# deleted = remove_document(document_id)

# print("\nDeletion successful:", deleted)

# print("\nAfter deletion:")
# vector_store.load_index()
# print("FAISS vectors:", vector_store.index.ntotal)

# remaining = [
#     item for item in vector_store.vector_metadata
#     if item["document_id"] == document_id
# ]
# print("Deleted document vectors remaining:", len(remaining))

# # Rebuild FAISS
# chunks = get_all_document_chunks()

# print("SQLite chunks:", len(chunks))

# total = vector_store.rebuild_index(chunks)

# vector_store.save_index()

# print("FAISS vectors:", total)
# print("Metadata entries:", len(vector_store.vector_metadata))

# vector_store.load_index()

# sqlite_chunks = get_all_document_chunks()

# print("SQLite chunks:", len(sqlite_chunks))
# print("FAISS vectors:", vector_store.index.ntotal)
# print("FAISS metadata:", len(vector_store.vector_metadata))



# test 
vector_store.initialize_vector_store()

print("FAISS vectors:", vector_store.index.ntotal)
print("Metadata entries:", len(vector_store.vector_metadata))


# Simulate a scenario where the FAISS index is outdated compared to the SQLite database

chunks = get_all_document_chunks()

# Deliberately create an outdated index.
vector_store.rebuild_index(chunks[:-1])
vector_store.save_index()

print("Before initialization:")
print("FAISS vectors:", vector_store.index.ntotal)
print("SQLite chunks:", len(chunks))

# Test automatic recovery.
vector_store.initialize_vector_store()

print("\nAfter initialization:")
print("FAISS vectors:", vector_store.index.ntotal)
print("Metadata entries:", len(vector_store.vector_metadata))