from fastembed import TextEmbedding
import math


model = TextEmbedding(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


def generate_embedding(text: str):

    embeddings = list(model.embed([text]))

    return embeddings[0].tolist()


def generate_chunk_embeddings(chunks: list[str]):

    embeddings = []

    for chunk in chunks:

        embedding = generate_embedding(chunk)

        embeddings.append(embedding)

    return embeddings

# Add the cosine similarity function
# def cosine_similarity(vector_a: list[float], vector_b: list[float]):
#     dot_product = sum(a * b for a, b in zip(vector_a, vector_b))

#     magnitude_a = math.sqrt(sum(a ** 2 for a in vector_a))
#     magnitude_b = math.sqrt(sum(b ** 2 for b in vector_b))

#     similarity = dot_product / (magnitude_a * magnitude_b)

#     return similarity

# A better function that handles different vector lenght and zero vectors
def cosine_similarity(vector_a: list[float], vector_b: list[float]):
    if len(vector_a) != len(vector_b):
        raise ValueError("Vectors must have the same dimensions")

    dot_product = sum(a * b for a, b in zip(vector_a, vector_b))

    magnitude_a = math.sqrt(sum(a ** 2 for a in vector_a))
    magnitude_b = math.sqrt(sum(b ** 2 for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        raise ValueError("Cannot calculate similarity for zero vectors")

    similarity = dot_product / (magnitude_a * magnitude_b)

    return similarity