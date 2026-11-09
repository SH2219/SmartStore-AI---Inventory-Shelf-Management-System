# Import LangChain Document for annotated return values.
from langchain_core.documents import Document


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
