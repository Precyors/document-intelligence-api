from openai import OpenAI
from app.core.config import settings
from app.services.retrieval_service import prepare_rag_prompt


client = OpenAI(
    api_key=settings.groq_api_key,
    base_url="https://api.groq.com/openai/v1"
)

def generate_answer(prompt: str):
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3
    )

    answer = response.choices[0].message.content

    return answer

def answer_question(question: str, top_k: int = 5):
    prompt = prepare_rag_prompt(
        query=question,
        top_k=top_k
    )  

    if prompt is None:
        return "I couldn't find relevant information in the uploaded documents to answer your question."

    answer = generate_answer(prompt)

    return answer

