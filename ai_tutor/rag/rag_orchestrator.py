# ai_tutor/rag/rag_orchestrator.py

from ai_tutor.ncert.retriever import NCERTRetriever
from ai_tutor.guards.context_guard import is_out_of_context
from ai_tutor.llm.groq_client import GroqLLMClient


class RAGOrchestrator:
    def __init__(self):
        self.retriever = NCERTRetriever()
        self.llm = GroqLLMClient()

    def answer(self, question: str) -> dict:
        chunks = self.retriever.retrieve(question)

        if is_out_of_context(chunks, question):
            return {
                "ok": False,
                "in_syllabus": False,
                "message": "This question is outside the NCERT Class 7 Science syllabus."
            }

        context = [c["content"] for c in chunks]

        answer = self.llm.generate_answer(
            question=question,
            context_chunks=context
        )

        chapters = list({
            c["metadata"].get("chapter_name", "Unknown")
            for c in chunks
        })

        return {
            "ok": True,
            "in_syllabus": True,
            "answer": answer,
            "chapters_used": chapters
        }
