from app.services.retrieval_service import prepare_rag_prompt, semantic_search
from app.services.llm_service import generate_answer, answer_question

# prompt = "Explain what a database is in simple terms."

# answer = generate_answer(prompt)

# print(answer)

# Test the complete RAG pipeline
# question = "How do I know if customers genuinely want my product?"

# answer = answer_question(
#     question=question,
#     top_k=5
# )

# print(answer)

# Inspect actual information sent to LLM before it generates an answer
#question = "How do I know if customers genuinely want my product?"
# question = "Explain quantum entanglement in particle physics."

# prompt = prepare_rag_prompt(
#     query=question,
#     top_k=5
# )

# print("\n========== RETRIEVED CONTEXT ==========\n")
# print(prompt)

# answer = generate_answer(prompt)

# print("\n========== GENERATED ANSWER ==========\n")
# print(answer)

# question = "How do I know if customers genuinely want my product?"

# results = semantic_search(
#     query=question,
#     top_k=5
# )

# for result in results:
#     print(
#         result["chunk_index"],
#         result["similarity"],
#         result["chunk_text"][:100]
#     )


# 
question = "Explain quantum entanglement in particle physics."

answer = answer_question(
    question=question,
    top_k=5
)

print(answer)