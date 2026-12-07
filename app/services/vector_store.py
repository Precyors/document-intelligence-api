# Create a seperate FAISS service
import faiss
import numpy as np
import json
from pathlib import Path
from app.db.database import get_all_document_chunks

EMBEDDING_DIMENSION = 384
INDEX_PATH = Path("database/faiss.index")
METADATA_PATH = Path("database/faiss_metadata.json")

index = faiss.IndexFlatIP(EMBEDDING_DIMENSION)

vector_metadata = []

# Add embeddings to the index
# def add_embeddings(embeddings: list[list[float]]):
#     vectors = np.array(embeddings, dtype="float32")

#     faiss.normalize_L2(vectors)

#     index.add(vectors)

#     return index.ntotal

# v2: stores metadata whenever we add vectors to FAISS
def add_embeddings(
    embeddings: list[list[float]],
    metadata: list[dict]
):
    if len(embeddings) != len(metadata):
        raise ValueError("Embeddings and metadata must have the same length")

    for embedding in embeddings:
        if len(embedding) != EMBEDDING_DIMENSION:
            raise ValueError(
                f"Each embedding must have {EMBEDDING_DIMENSION} dimensions."
        )

    vectors = np.array(embeddings, dtype="float32")

    faiss.normalize_L2(vectors)

    # index.add(vectors)

    # vector_metadata.extend(metadata)

    new_metadata=list(metadata)
    previous_count = index.ntotal
    previous_metadata_count = len(vector_metadata)

    try:
        index.add(vectors)
        vector_metadata.extend(new_metadata)

    except Exception:
        ids_to_remove = np.arange(
        previous_count,
        index.ntotal,
        dtype="int64"
    )

        if len(ids_to_remove) > 0:
            index.remove_ids(ids_to_remove)

        del vector_metadata[previous_metadata_count:]

        raise
    # list(metadata) creates a separate list before FAISS is modified. This moves the metadata preparation step ahead of the index update.

    return index.ntotal

# # Create the search function. a way to search the added embeddings
# def search_embeddings(query_embedding: list[float], top_k: int = 5):
#     query_vector = np.array(
#         [query_embedding],
#         dtype="float32"
#     )

#     faiss.normalize_L2(query_vector)

#     distances, indices = index.search(query_vector, top_k)

#     return distances[0], indices[0]


# V2: Retrive metadata during search
def search_embeddings(query_embedding: list[float], top_k: int = 5):
    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    if len(query_embedding) != EMBEDDING_DIMENSION:
        raise ValueError(
            f"Query embedding must have {EMBEDDING_DIMENSION} dimensions."
        )

    try:
        query_vector = np.asarray(
            query_embedding,
            dtype="float32"
        ).reshape(1, -1)
    except (TypeError, ValueError):
        raise ValueError(
            "Query embedding must contain only numeric values."
        )

    if not np.all(np.isfinite(query_vector)):
        raise ValueError(
            "Query embedding must contain only finite values."
        )

    if not np.any(query_vector):
        raise ValueError("Query embedding cannot be a zero vector.")

    faiss.normalize_L2(query_vector)

    distances, indices = index.search(query_vector, top_k)

    results = []

    for score, idx in zip(distances[0], indices[0]):
        if idx == -1:
            continue

        results.append({
            "similarity": float(score),
            "metadata": vector_metadata[idx]
        })

    return results

def rebuild_index(chunks: list[dict]):
    index.reset()
    vector_metadata.clear()

    if not chunks:
        return 0

    embeddings = [
        chunk["embedding"]
        for chunk in chunks
    ]

    metadata = [
        {
            "document_id": chunk["document_id"],
            "chunk_index": chunk["chunk_index"],
            "original_filename": chunk["original_filename"]
        }
        for chunk in chunks
    ]

    return add_embeddings(embeddings, metadata)


# Save the index and metadata to the disk
# def save_index():
#     INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)

#     # Save the FAISS index
#     faiss.write_index(index, str(INDEX_PATH))

#     # Save the metadata
#     with METADATA_PATH.open("w", encoding="utf-8") as file:
#         json.dump(vector_metadata, file, indent=4)

#     print("FAISS index and metadata saved successfully.")


def save_index():
    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)

    temporary_index_path = INDEX_PATH.with_suffix(".tmp")
    temporary_metadata_path = METADATA_PATH.with_suffix(".tmp")

    try:
        # Save FAISS index to a temporary file.
        faiss.write_index(index, str(temporary_index_path))

        # Save metadata to a temporary file.
        with temporary_metadata_path.open("w", encoding="utf-8") as file:
            json.dump(vector_metadata, file, indent=4)

        # Replace the existing files only after both temporary saves succeed.
        temporary_index_path.replace(INDEX_PATH)
        temporary_metadata_path.replace(METADATA_PATH)

        print("FAISS index and metadata saved successfully.")

    finally:
        # Remove any temporary files left behind.
        if temporary_index_path.exists():
            temporary_index_path.unlink()

        if temporary_metadata_path.exists():
            temporary_metadata_path.unlink()

# Load the saved FAISS index when your application starts

def load_index():
    global index

    if not INDEX_PATH.exists() or not METADATA_PATH.exists():
        return False

    # Load the FAISS index
    index = faiss.read_index(str(INDEX_PATH))

    # Load the metadata
    with METADATA_PATH.open("r", encoding="utf-8") as file:
        saved_metadata = json.load(file)

    vector_metadata.clear()
    vector_metadata.extend(saved_metadata)

    # Make sure vectors and metadata match
    if index.ntotal != len(vector_metadata):
        raise ValueError(
            "FAISS index and metadata contain different numbers of entries."
        )

    print("FAISS index and metadata loaded successfully.")

    return True

# # v1
# # Create an initialization function
# def initialize_vector_store():
#     loaded = load_index()

#     if loaded:
#         return

#     print("No saved FAISS index found. Building from SQLite...")

#     chunks = get_all_document_chunks()

#     total = rebuild_index(chunks)

#     save_index()

#     print(f"FAISS index initialized with {total} vectors.")


# v2
# Create an initialization function that checks if the FAISS index is synchronized with the SQLite database
def initialize_vector_store():
    # v1: previously, we just tried to load the index and if it failed, we rebuilt it. Now we want to validate the index against the SQLite database.
    # loaded = load_index()
    #v2: enhance the initialization process to validate the FAISS index against the SQLite database
    try:
     loaded = load_index()

    except Exception as error:
     print(f"Could not load saved FAISS index: {error}")
     loaded = False

    chunks = get_all_document_chunks()
    #v1
    #if loaded and index.ntotal == len(chunks):

    # v2
    # better to use a validation function to check if the FAISS index and metadata are synchronized with the SQLite database
    if loaded and validate_index(chunks):
    
        print("FAISS index is synchronized with SQLite.")
        return

    print("FAISS index is missing or outdated. Rebuilding from SQLite...")

    total = rebuild_index(chunks)

    save_index()

    print(f"FAISS index initialized with {total} vectors.")

# validity check function to ensure that the FAISS index and metadata are synchronized with the SQLite database
def validate_index(chunks: list[dict]):
    if index.ntotal != len(chunks):
        return False

    if len(vector_metadata) != len(chunks):
        return False

    sqlite_records = sorted(
        (
            chunk["document_id"],
            chunk["chunk_index"],
            chunk["original_filename"]
        )
        for chunk in chunks
    )

    faiss_records = sorted(
        (
            item["document_id"],
            item["chunk_index"],
            item["original_filename"]
        )
        for item in vector_metadata
    )

    return sqlite_records == faiss_records

