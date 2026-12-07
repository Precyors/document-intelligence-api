def test_inspect_stored_embedding_dimensions(stored_chunks):
    from collections import Counter

    dimensions = Counter(
        len(chunk["embedding"])
        for chunk in stored_chunks
    )

    print("\nEmbedding dimensions in SQLite:")
    print(dimensions)


# Temporary test
def test_inspect_invalid_embeddings(stored_chunks):
    for chunk in stored_chunks:
        if len(chunk["embedding"]) != vector_store.EMBEDDING_DIMENSION:
            print("\nInvalid embedding found:")
            print(f"Document ID: {chunk['document_id']}")
            print(f"Filename: {chunk['original_filename']}")
            print(f"Chunk index: {chunk['chunk_index']}")
            print(f"Embedding dimensions: {len(chunk['embedding'])}")
            print(f"Chunk text: {chunk['chunk_text'][:200]}")


from app.db.database import get_document_by_id

def test_inspect_synthid_document(stored_chunks):
    document_id = "718439a2-11cc-4ee2-a430-01a8e5990033"

    document = get_document_by_id(document_id)

    print("\nDocument record:")
    print(document)

    print("\nAll chunks belonging to SynthID.pdf:")

    for chunk in stored_chunks:
        if chunk["document_id"] == document_id:
            print(f"\nChunk {chunk['chunk_index']}:")
            print(chunk["chunk_text"][:300])
            print(f"Embedding dimensions: {len(chunk['embedding'])}")


def test_inspect_synthid_document(stored_chunks):
    document_id = "718439a2-11cc-4ee2-a430-01a8e5990033"

    document = get_document_by_id(document_id)

    print("\nDocument metadata:")
    for key, value in document.items():
        if key != "extracted_text":
            print(f"{key}: {value}")

    print("\nExtracted text length:")
    print(len(document["extracted_text"]))

# 
def test_prepare_synthid_repair():
    from app.db.database import get_document_by_id
    from app.services.chunking_service import chunk_text
    from app.services.embedding_service import generate_chunk_embeddings

    document_id = "718439a2-11cc-4ee2-a430-01a8e5990033"

    document = get_document_by_id(document_id)

    chunks = chunk_text(document["extracted_text"])
    embeddings = generate_chunk_embeddings(chunks)

    print("\nRepair preview:")
    print(f"Number of chunks: {len(chunks)}")
    print(f"Number of embeddings: {len(embeddings)}")
    print(f"Embedding dimensions: {set(len(e) for e in embeddings)}")
    print(f"First chunk: {chunks[0][:200]}")

def test_repair_synthid_chunks():
    from app.db.database import (
        get_document_by_id,
        replace_document_chunks,
        get_document_chunks
    )
    from app.services.chunking_service import chunk_text
    from app.services.embedding_service import generate_chunk_embeddings

    document_id = "718439a2-11cc-4ee2-a430-01a8e5990033"

    # Retrieve the original extracted text.
    document = get_document_by_id(document_id)

    # Regenerate chunks and embeddings.
    chunks = chunk_text(document["extracted_text"])
    embeddings = generate_chunk_embeddings(chunks)

    # Replace the corrupted records in one transaction.
    replaced_count = replace_document_chunks(
        document_id,
        chunks,
        embeddings
    )

    # Verify the records stored in SQLite.
    saved_chunks = get_document_chunks(document_id)

    print("\nRepair results:")
    print(f"Chunks replaced: {replaced_count}")
    print(f"Chunks in database: {len(saved_chunks)}")
    print(
        "Embedding dimensions:",
        {len(chunk["embedding"]) for chunk in saved_chunks}
    )

    assert replaced_count == 23
    assert len(saved_chunks) == 23
    assert all(
        len(chunk["embedding"]) == 384
        for chunk in saved_chunks
    )

def test_rebuild_vector_store_after_repair(stored_chunks):
    from app.services.vector_store import (
        rebuild_index,
        save_index,
        validate_index
    )

    rebuilt_count = rebuild_index(stored_chunks)

    save_index()

    print("\nFAISS rebuild results:")
    print(f"Vectors rebuilt: {rebuilt_count}")
    print(f"FAISS vector count: {vector_store.index.ntotal}")
    print(f"Metadata count: {len(vector_store.vector_metadata)}")

    assert rebuilt_count == len(stored_chunks)
    assert vector_store.index.ntotal == len(stored_chunks)
    assert len(vector_store.vector_metadata) == len(stored_chunks)
    assert validate_index(stored_chunks)


def test_verify_database_after_repair():
    from app.db.database import get_document_chunks

    document_id = "718439a2-11cc-4ee2-a430-01a8e5990033"

    chunks = get_document_chunks(document_id)

    print("\nDatabase verification:")
    print(f"Number of chunks: {len(chunks)}")
    print(
        "Embedding dimensions:",
        {len(chunk["embedding"]) for chunk in chunks}
    )

    for chunk in chunks:
        if len(chunk["embedding"]) != 384:
            print("Invalid chunk:", chunk["chunk_index"], chunk["chunk_text"])