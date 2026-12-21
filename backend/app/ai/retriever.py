# Import LangChain Document for annotated return values.
from langchain_core.documents import Document

# Import settings for the relevance distance threshold.
from app.core.config import settings

# Import response chunk schema used by the ask API.
from app.schemas.ai import AIRagChunk


# Build the store-scoped metadata filter used by similarity search.
def build_store_filter(store_id: int) -> dict:
    # Always allow global policy plus exact store matches.
    return {
        "$or": [
            {"scope": {"$eq": "global"}},
            {
                "$and": [
                    {"scope": {"$eq": "store"}},
                    {"store_id": {"$eq": store_id}},
                ]
            },
        ]
    }


# Retrieve top-k chunks for one store without calling a chat model.
def search_knowledge_chunks(
    vector_store,
    query: str,
    store_id: int,
    top_k: int = 5,
) -> list[tuple[Document, float]]:
    # Run similarity search with scores so callers can inspect ranking quality.
    return vector_store.similarity_search_with_score(
        query,
        k=top_k,
        filter=build_store_filter(store_id),
    )


# Keep only chunks whose distance score is within the configured threshold.
def filter_relevant_chunks(
    results: list[tuple[Document, float]],
    max_distance: float | None = None,
) -> list[tuple[Document, float]]:
    # Prefer an explicit threshold, otherwise use the project default.
    threshold = settings.RAG_MAX_DISTANCE if max_distance is None else max_distance
    # pgvector cosine distance: lower means closer/more relevant.
    return [(document, score) for document, score in results if score <= threshold]


# Convert LangChain documents into API citation objects.
def map_documents_to_rag_chunks(
    results: list[tuple[Document, float]],
) -> list[AIRagChunk]:
    chunks: list[AIRagChunk] = []
    for document, score in results:
        metadata = document.metadata or {}
        chunks.append(
            AIRagChunk(
                chunk_id=str(metadata.get("chunk_id") or metadata.get("id") or ""),
                source_type=str(metadata.get("source_type") or "markdown"),
                title=str(metadata.get("title") or "Untitled"),
                content=document.page_content,
                score=float(score),
                source=metadata.get("source"),
                scope=metadata.get("scope"),
            )
        )
    return chunks


# High-level retrieval helper used by the ask service.
def retrieve_store_context(
    vector_store,
    query: str,
    store_id: int,
    top_k: int = 5,
    max_distance: float | None = None,
) -> tuple[list[AIRagChunk], bool]:
    # Fetch ranked candidates for the requested store scope.
    raw_results = search_knowledge_chunks(
        vector_store,
        query=query,
        store_id=store_id,
        top_k=top_k,
    )
    # Drop weak matches so the model is not fed noisy context.
    relevant = filter_relevant_chunks(raw_results, max_distance=max_distance)
    # Map surviving documents into the public response shape.
    chunks = map_documents_to_rag_chunks(relevant)
    # Tell callers when retrieval quality was too low to answer confidently.
    has_sufficient_context = len(chunks) > 0
    return chunks, has_sufficient_context
