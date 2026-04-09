import re
from collections import Counter

from groq import Groq
from backend.app.config import GROQ_API_KEY

client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None


def _tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def _retrieve_context(question: str, records: list[dict[str, str]], top_k: int = 3) -> list[str]:
    query_terms = Counter(_tokenize(question))
    if not query_terms:
        return []

    scored_chunks = []
    for record in records:
        chunk_text = record["text"]
        chunk_terms = Counter(_tokenize(chunk_text))
        score = sum(query_terms[token] * chunk_terms[token] for token in query_terms)
        if score > 0:
            scored_chunks.append((score, chunk_text))

    scored_chunks.sort(key=lambda item: item[0], reverse=True)
    return [chunk for _, chunk in scored_chunks[:top_k]]


def _fallback_answer(question: str, context_chunks: list[str], audience: str) -> str:
    if not context_chunks:
        return "I could not find relevant text in the uploaded PDF for that question."

    joined_context = "\n\n".join(context_chunks)
    if audience.lower().strip() == "lawyer":
        return (
            "LLM generation is unavailable right now. From a legal-review perspective, the most "
            "relevant extracted material is reproduced below for interpretive analysis:\n\n"
            f"{joined_context}\n\n"
            "This passage should be read as the operative text most directly responsive to the query, "
            "and any legal conclusion should remain confined to what is expressly stated in the document."
        )

    return (
        "LLM generation is unavailable right now. Here is the most relevant text from the uploaded PDF:\n\n"
        f"{joined_context}"
    )


def _build_prompt(question: str, context: str, audience: str) -> str:
    audience = audience.lower().strip()
    if audience == "lawyer":
        style_instruction = (
            "Answer from a lawyer's perspective. Use precise legal and regulatory terminology, "
            "adopt a formal tone, and provide a more detailed explanation with nuanced wording. "
            "Where appropriate, refer to obligations, eligibility, compliance, liabilities, "
            "procedural implications, and interpretive considerations."
        )
    else:
        style_instruction = (
            "Answer for a general citizen in plain, direct language. Keep the explanation easy to "
            "understand, avoid unnecessary jargon, and focus on what the document means in practice."
        )

    return f"""
Answer the question using ONLY the context below.

If the answer is not supported by the context, say that clearly.

{style_instruction}

Context:
{context}

Question:
{question}
"""


def answer_question(question: str, records: list[dict[str, str]], audience: str = "general") -> str:
    context_chunks = _retrieve_context(question, records)
    context = "\n\n".join(context_chunks)

    if not context:
        return "I could not find relevant information in the uploaded PDF for that question."

    prompt = _build_prompt(question, context, audience)

    if client is None:
        return _fallback_answer(question, context_chunks, audience)

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    except Exception:
        return _fallback_answer(question, context_chunks, audience)
