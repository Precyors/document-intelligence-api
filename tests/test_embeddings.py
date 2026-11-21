from app.services.embedding_service import generate_embedding


text = "Machine learning helps computers learn from data."

embedding = generate_embedding(text)

print("Embedding generated successfully")
print("Vector dimensions:", len(embedding))
print("First 10 values:", embedding[:10])

# test chunk embeddings
from app.services.embedding_service import generate_chunk_embeddings


chunks = [
    "Machine learning helps computers learn from data.",
    "Neural networks are used in deep learning.",
    "Regularisation helps prevent overfitting."
]

chunk_embeddings = generate_chunk_embeddings(chunks)

print("\nNumber of chunks:", len(chunks))
print("Number of embeddings:", len(chunk_embeddings))

for i, embedding in enumerate(chunk_embeddings):
    print(f"Chunk {i + 1} dimensions:", len(embedding))



from app.services.embedding_service import cosine_similarity
# Test identical vectors
vector_a = [1, 2, 3]
vector_b = [1, 2, 3]

similarity = cosine_similarity(vector_a, vector_b)

print("Similarity:", similarity)

# Test perpendicular vectors
vector_a = [1, 0]
vector_b = [0, 1]

similarity = cosine_similarity(vector_a, vector_b)

print("Similarity:", similarity)

# Test vectors pointing in opposite directions
vector_a = [1, 0]
vector_b = [-1, 0]

similarity = cosine_similarity(vector_a, vector_b)

print("Similarity:", similarity)

# Test vectors with different dimensions
try:
    cosine_similarity([1, 2, 3], [1, 2])
except ValueError as error:
    print("Dimension error:", error)


# Test zero vector
try:
    cosine_similarity([0, 0, 0], [1, 2, 3])
except ValueError as error:
    print("Zero vector error:", error)




embedding = generate_embedding("I love machine learning")

print("Embedding dimensions:", len(embedding))