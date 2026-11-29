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



# # test 
# vector_store.initialize_vector_store()

# print("FAISS vectors:", vector_store.index.ntotal)
# print("Metadata entries:", len(vector_store.vector_metadata))


# # Simulate a scenario where the FAISS index is outdated compared to the SQLite database

# chunks = get_all_document_chunks()

# # Deliberately create an outdated index.
# vector_store.rebuild_index(chunks[:-1])
# vector_store.save_index()

# print("Before initialization:")
# print("FAISS vectors:", vector_store.index.ntotal)
# print("SQLite chunks:", len(chunks))

# # Test automatic recovery.
# vector_store.initialize_vector_store()

# print("\nAfter initialization:")
# print("FAISS vectors:", vector_store.index.ntotal)
# print("Metadata entries:", len(vector_store.vector_metadata))


# # Simulate corrupted metadata scenario
# chunks = get_all_document_chunks()

# # Load the current index.
# vector_store.load_index()

# # Deliberately corrupt one metadata entry.
# vector_store.vector_metadata[0]["document_id"] = "incorrect-document-id"

# # Save the corrupted metadata.
# vector_store.save_index()

# print("Before initialization:")
# print("FAISS vectors:", vector_store.index.ntotal)
# print("SQLite chunks:", len(chunks))
# print("Metadata valid:", vector_store.validate_index(chunks))

# # Attempt automatic recovery.
# vector_store.initialize_vector_store()

# print("\nAfter initialization:")
# print("FAISS vectors:", vector_store.index.ntotal)
# print("Metadata entries:", len(vector_store.vector_metadata))
# print("Metadata valid:", vector_store.validate_index(chunks))

# Test the scenario where the FAISS index is missing, but the SQLite database has data. The system should rebuild the index from the database.

# Temporarily hide the saved FAISS index.
backup_path = vector_store.INDEX_PATH.with_suffix(".index.bak")

vector_store.INDEX_PATH.replace(backup_path)

try:
    vector_store.initialize_vector_store()

finally:
    if backup_path.exists():
        backup_path.replace(vector_store.INDEX_PATH)


# test the scenario where the metadata file is corrupted. The system should handle the error gracefully and rebuild the index from the database.
backup_path = vector_store.METADATA_PATH.with_suffix(".json.bak")

# Back up the original metadata.
vector_store.METADATA_PATH.replace(backup_path)

try:
    # Create deliberately invalid JSON.
    vector_store.METADATA_PATH.write_text(
        "{invalid json",
        encoding="utf-8"
    )

    vector_store.initialize_vector_store()

finally:
    # Restore the original metadata.
    if vector_store.METADATA_PATH.exists():
        vector_store.METADATA_PATH.unlink()

    if backup_path.exists():
        backup_path.replace(vector_store.METADATA_PATH)


# test the scenario where the FAISS index file is corrupted. The system should handle the error gracefully and rebuild the index from the database.
from app.services import vector_store

backup_path = vector_store.INDEX_PATH.with_suffix(".index.bak")

# Back up the original FAISS index.
vector_store.INDEX_PATH.replace(backup_path)

try:
    # Write invalid data into the index file.
    vector_store.INDEX_PATH.write_text(
        "this is not a valid FAISS index",
        encoding="utf-8"
    )

    vector_store.initialize_vector_store()

finally:
    # Restore the original index file.
    if vector_store.INDEX_PATH.exists():
        vector_store.INDEX_PATH.unlink()

    if backup_path.exists():
        backup_path.replace(vector_store.INDEX_PATH)