from langchain_text_splitters import RecursiveCharacterTextSplitter
from typing import List, Dict

def get_vector_store(text: str):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_text(text)

    records: List[Dict[str, str]] = [
        {"id": f"doc-{i}", "text": chunk}
        for i, chunk in enumerate(chunks)
        if chunk.strip()
    ]

    if not records:
        raise ValueError("No readable text could be extracted from the PDF.")

    return records
