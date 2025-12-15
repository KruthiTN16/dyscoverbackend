# ai_tutor/llm/groq_client.py

import os
from groq import Groq


class GroqLLMClient:
    """
    Groq LLaMA client for Dyscover AI Tutor
    """

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError("GROQ_API_KEY not set")

        self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"

    def generate_answer(
        self,
        question: str,
        context_chunks: list[str],
        mode: str = "STRICT",  # STRICT | RELAXED
    ) -> str:
        """
        STRICT  -> answer only from context (NCERT)
        RELAXED -> prefer context, allow limited general knowledge (YouTube)
        """

        context_text = "\n\n".join(context_chunks)

        if mode == "STRICT":
            system_prompt = (
                "You are a Class 7 NCERT Science tutor.\n"
                "Answer ONLY using the given textbook content.\n"
                "If the answer is not in the content, say:\n"
                "'This question is not related to the current lesson.'\n"
                "Use simple words and short sentences."
            )

        else:  # RELAXED (YouTube)
            system_prompt = (
                "You are a helpful science tutor for students.\n"
                "Rules:\n"
                "- Prefer using the provided video transcript context.\n"
                "- If the video does not fully explain the answer, you MAY use basic science knowledge.\n"
                "- Do NOT answer questions unrelated to the topic of the video.\n"
                "- Keep explanations simple and student-friendly.\n"
            )

        user_prompt = f"""
CONTEXT:
{context_text}

QUESTION:
{question}

ANSWER:
"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3 if mode == "RELAXED" else 0.1,
            max_tokens=400,
        )

        return response.choices[0].message.content.strip()
