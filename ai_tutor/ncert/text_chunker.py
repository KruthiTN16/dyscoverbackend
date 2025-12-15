# ai_tutor/ncert/text_chunker.py

from langchain_text_splitters import RecursiveCharacterTextSplitter



def chunk_ncert_text(
    text: str,
    metadata: dict,
    chunk_size: int = 800,
    chunk_overlap: int = 150
):
    """
    Splits NCERT chapter text into overlapping chunks
    and attaches metadata to each chunk.
    """

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ".", " ", ""]
    )

    chunks = splitter.split_text(text)

    chunk_objects = []

    for i, chunk in enumerate(chunks):
        chunk_objects.append({
            "content": chunk.strip(),
            "metadata": {
                **metadata,
                "chunk_id": i
            }
        })

    return chunk_objects
