import faiss
import numpy as np

# Create three sample embeddings
embeddings = np.array([
    [1.0, 0.0, 0.0],
    [0.0, 1.0, 0.0],
    [0.9, 0.1, 0.0]
], dtype="float32")

# Get the number of dimensions
dimension = embeddings.shape[1]

# Create a FAISS index
index = faiss.IndexFlatL2(dimension)

# Add embeddings to the index
index.add(embeddings)

print("Number of vectors:", index.ntotal)


# Create a query embedding
query = np.array([
    [0.85, 0.15, 0.0]
], dtype="float32")

# Search for the 2 nearest vectors
distances, indices = index.search(query, 2)

print("Distances:", distances)
print("Indices:", indices)