from langchain_core.documents import (
    Document,
)  # Shared LangChain text-and-metadata type.
from langchain_text_splitters import (  # Recommended general-purpose splitter package.
    RecursiveCharacterTextSplitter,
)


# Break loaded documents into retrieval-sized chunks while preserving metadata.
def split_documents(
    # Accept the documents produced by the loader stage.
    documents: list[Document],
    # Limit each chunk to roughly 500 characters by default.
    chunk_size: int = 500,
    # Repeat up to 80 characters between neighboring chunks to preserve boundary context.
    chunk_overlap: int = 80,
) -> list[Document]:
    # Configure a splitter that tries structural boundaries before individual characters.
    splitter = RecursiveCharacterTextSplitter(
        # Pass the configurable maximum chunk size to LangChain.
        chunk_size=chunk_size,
        # Pass the configurable overlap used between adjacent chunks.
        chunk_overlap=chunk_overlap,
        # Ask LangChain to record where each chunk began in the original document.
        add_start_index=True,
        # Prefer Markdown headings, then paragraphs, lines, words, and finally characters.
        separators=["\n## ", "\n### ", "\n\n", "\n", " ", ""],
    )
    # Split every document and copy its original metadata onto each resulting chunk.
    chunks = splitter.split_documents(documents)

    # Number the final chunks in deterministic processing order.
    for index, chunk in enumerate(chunks):
        # Store the chunk number for debugging, citations, and future stable-ID work.
        chunk.metadata["chunk_index"] = index

    # Return chunks ready for embedding and vector storage.
    return chunks
