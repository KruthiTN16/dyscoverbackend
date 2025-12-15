import os
from typing import List
import fitz  # PyMuPDF


class NCERTPDFLoader:
    """
    Responsible ONLY for extracting raw text from NCERT PDFs
    """

    def __init__(self, pdf_path: str):
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        self.pdf_path = pdf_path

    def extract_text(self) -> str:
        """
        Extract full text from PDF page by page
        """
        doc = fitz.open(self.pdf_path)
        pages_text: List[str] = []

        for page_number, page in enumerate(doc):
            text = page.get_text("text")
            if text:
                cleaned = self._clean_text(text)
                pages_text.append(cleaned)

        doc.close()
        return "\n".join(pages_text)

    @staticmethod
    def _clean_text(text: str) -> str:
        """
        Basic cleaning for NCERT PDFs
        """
        text = text.replace("\n\n", "\n")
        text = text.replace("\t", " ")
        text = text.strip()
        return text
