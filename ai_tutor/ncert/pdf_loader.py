# ai_tutor/ncert/pdf_loader.py

import os
import pdfplumber


class NCERTPDFLoader:
    """
    Extracts clean text from an NCERT PDF.
    """

    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path

        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF not found: {pdf_path}")

    def extract_text(self) -> str:
        full_text = []

        with pdfplumber.open(self.pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text:
                    full_text.append(text)

        return "\n".join(full_text)
