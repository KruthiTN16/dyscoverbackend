from ai_tutor.youtube.retriever import YTRetriever
from ai_tutor.llm.groq_client import GroqLLMClient
from ai_tutor.youtube.context_guard import is_out_of_context



class YTRAGOrchestrator:
    def __init__(self):
        self.retriever = YTRetriever()
        self.llm = GroqLLMClient()

    def answer(self, question: str, video_id: str):
        chunks = self.retriever.retrieve(question, video_id)

        # 🚫 Case 3: totally unrelated (no retrieval at all)
        if not chunks:
            return {
                "ok": False,
                "answer": "This question is not related to the selected video.",
                "source": "YOUTUBE",
                "video_id": video_id
            }

        # 📌 Case 1 & 2: related topic
        context = [c["content"] for c in chunks]

        # 🔁 If video context is weak, LLM will naturally fall back
        answer = self.llm.generate_answer(
            question=question,
            context_chunks=context,
            mode="RELAXED"  
        )

        return {
            "ok": True,
            "answer": answer,
            "source": "YOUTUBE",
            "video_id": video_id
        }
