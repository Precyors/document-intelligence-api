from app.services.embedding_service import (
    generate_embedding,
    generate_chunk_embeddings
)

from app.db.database import get_all_document_chunks, update_document_chunk_embedding
from app.services.vector_store import (
    add_embeddings,
    search_embeddings,
    rebuild_index,save_index
)

from app.services import vector_store

# Load existing chunks from SQLite
stored_chunks = get_all_document_chunks()
# Rebuild the FAISS index
# total = rebuild_index(stored_chunks)

#print("Vectors loaded from SQLite:", total)

embedding_lengths = [
    len(chunk["embedding"])
    for chunk in stored_chunks
]

print("Total chunks:", len(stored_chunks))
print("Embedding dimensions found:", sorted(set(embedding_lengths)))


# identify invalid embeddings
for chunk in stored_chunks:
    if len(chunk["embedding"]) != 384:
        print(
            "Invalid embedding:",
            chunk["document_id"],
            chunk["chunk_index"],
            len(chunk["embedding"])
        )

# 
for chunk in stored_chunks:
    if len(chunk["embedding"]) != 384:
        new_embedding = generate_embedding(chunk["chunk_text"])

        update_document_chunk_embedding(
            document_id=chunk["document_id"],
            chunk_index=chunk["chunk_index"],
            embedding=new_embedding
        )

        print(
            f"Repaired chunk {chunk['chunk_index']}: "
            f"{len(new_embedding)} dimensions"
        )
 


# Reload chunks after any repairs
stored_chunks = get_all_document_chunks()

# Rebuild the FAISS index
total = rebuild_index(stored_chunks)

print("Vectors loaded from SQLite:", total)


# Test semantic search using the rebuilt index
query = "How do I know if customers genuinely want my product?"

query_embedding = generate_embedding(query)

results = search_embeddings(
    query_embedding,
    top_k=5
)

for result in results:
    print(result)


# commented out this part because it was used for testing the embedding generation and FAISS storage, but now we are using the stored chunks from SQLite instead.
# chunks = [
#     "Python is a programming language.",
#     "Machine learning uses data to train models.",
#     "SQL is used to manage relationsal databases."
# ]

# # Generate embeddings for the chunks
# embeddings = generate_chunk_embeddings(chunks)

# Add embeddings to FAISS
# total = add_embeddings(embeddings)



# metadata = [
#     {"document_id": "doc_001", "chunk_index": 0},
#     {"document_id": "doc_001", "chunk_index": 1},
#     {"document_id": "doc_001", "chunk_index": 2}
# ]

# total = add_embeddings(embeddings, metadata)

# print("Vectors stored:", total)

# # Generate an embedding for the search query
# query = "How do I train an AI model?"

# query_embedding = generate_embedding(query)

# Search FAISS
# scores, indices = search_embeddings(
#     query_embedding,
#     top_k=2
# )

# print("Similarity scores:", scores)
# print("Matching indices:", indices)


# # V2: Search FAISS--now returns a list of dictionaries containing the similarity score and metadata rather than seperate array
# results = search_embeddings(
#     query_embedding,
#     top_k=2
# )

# for result in results:
#     print(result)

# call the save index function
save_index()


# Simulate losing the index
vector_store.index.reset()
vector_store.vector_metadata.clear()

print("Vectors before loading:", vector_store.index.ntotal)

# Restore the saved index
vector_store.load_index()

print("Vectors after loading:", vector_store.index.ntotal)
print("Metadata entries:", len(vector_store.vector_metadata))

