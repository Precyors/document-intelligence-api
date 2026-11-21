from app.db.database import get_all_document_chunks
from app.services.embedding_service import generate_embedding, cosine_similarity

def semantic_search(query: str, top_k: int = 5, similarity_threshold:float=0.30):

    query_embedding = generate_embedding(query)

    chunks = get_all_document_chunks()
    results = []

    for chunk in chunks:
        if len(chunk["embedding"]) != len(query_embedding):
            continue
        similarity = cosine_similarity(
            query_embedding,
            chunk["embedding"]
        )
        if similarity < similarity_threshold:
            continue

        results.append({
            "document_id": chunk["document_id"],
            "original_filename": chunk["original_filename"],
            "chunk_index": chunk["chunk_index"],
            "chunk_text": chunk["chunk_text"],
            "similarity": similarity
        })
    results.sort(
        key=lambda item: item["similarity"],
        reverse=True
        )

    return results[:top_k]


# # v1
# def build_context(results: list[dict]):
#     chunks = []

#     for result in results:
#         chunks.append(result["chunk_text"])

#     context = "\n\n".join(chunks)

#     return context

# V2: includes source information for traceability and citation
def build_context(results: list[dict]):
    chunks = []

    for result in results:
        chunk = f"""
Source: {result["original_filename"]}
Chunk: {result["chunk_index"]}

Content:
{result["chunk_text"]}
"""
        chunks.append(chunk)

    context = "\n\n".join(chunks)

    return context

def build_prompt(query: str, context: str):
    prompt = f"""
You are an assistant that answers questions using the supplied document context.

Context:
{context}

Question:
{query}

Instructions:
- Answer using the supplied context.
- Do not invent information.
- If the context is insufficient, say so.
"""
    return prompt


def prepare_rag_prompt(query: str, top_k: int = 5):
    results = semantic_search(
        query=query,
        top_k=top_k
    )
    if not results:
        return None

    context = build_context(results)

    prompt = build_prompt(
        query=query,
        context=context
    )

    return prompt