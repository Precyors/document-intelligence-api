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

    vectors = np.array(embeddings, dtype="float32")

    faiss.normalize_L2(vectors)

    index.add(vectors)

    vector_metadata.extend(metadata)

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
    query_vector = np.array(
        [query_embedding],
        dtype="float32"
    )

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
def save_index():
    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Save the FAISS index
    faiss.write_index(index, str(INDEX_PATH))

    # Save the metadata
    with METADATA_PATH.open("w", encoding="utf-8") as file:
        json.dump(vector_metadata, file, indent=4)

    print("FAISS index and metadata saved successfully.")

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

