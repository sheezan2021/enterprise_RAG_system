from langchain.text_splitter import RecursiveCharacterTextSplitter


def chunk_text(text: str, chunk_size: int = 512, chunk_overlap: int = 50) -> list[str]:
    """Split text into semantic chunks using recursive splitting"""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    return splitter.split_text(text)


def chunk_documents(documents: list[dict], chunk_size: int = 512, chunk_overlap: int = 50) -> list[dict]:
    """Chunk a list of document dicts, preserving metadata"""
    chunked = []
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    for doc in documents:
        text = doc.get("content", "")
        splits = splitter.split_text(text)
        for i, split in enumerate(splits):
            chunk = {
                "content": split,
                "source": doc.get("source", "unknown"),
                "page": doc.get("page", 0),
                "chunk_index": i,
            }
            # Preserve any extra metadata
            for key in doc:
                if key not in ("content", "source", "page"):
                    chunk[key] = doc[key]
            chunked.append(chunk)
    return chunked
