from app.services.retrieval_service import (
    build_context,
    build_prompt,
    prepare_rag_prompt,
    semantic_search
    )   


# results = [
#     {
#         "chunk_text": "Customers should describe how they currently solve the problem."
#     },
#     {
#         "chunk_text": "Look for evidence of commitment, not just verbal promises."
#     }
# ]

# context = build_context(results)

# print(context)

# # v2
# results = [
#     {
#         "chunk_text": "Customers should describe how they currently solve the problem."
#     },
#     {
#         "chunk_text": "Look for evidence of commitment, not just verbal promises."
#     }
# ]

# context = build_context(results)

# query = "How do I know if customers genuinely want my product?"

# prompt = build_prompt(
#     query=query,
#     context=context
# )

# print(prompt)


# Test the rag prompt preparation function
# query = "How do I know if customers genuinely want my product?"

# prompt = prepare_rag_prompt(
#     query=query,
#     top_k=5
# )

# print(prompt)

results = semantic_search(
    query="How do I know if customers genuinely want my product?",
    top_k=5,
    similarity_threshold=0.30
)

for result in results:
    print(result["similarity"], result["chunk_index"])