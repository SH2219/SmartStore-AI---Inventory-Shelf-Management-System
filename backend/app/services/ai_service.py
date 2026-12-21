from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.ai.chain import generate_grounded_answer
from app.ai.retriever import retrieve_store_context
from app.ai.vector_store import get_vector_store
from app.core.config import settings
from app.crud.store import get_store_by_id
from app.schemas.ai import AIAskRequest, AIAskResponse


def _build_suggestions(chunks, has_sufficient_context: bool) -> list[str]:
    suggestions: list[str] = []
    if not has_sufficient_context:
        suggestions.append(
            "Index knowledge with the ai-tools indexer, then ask again."
        )
        suggestions.append(
            "Try a more specific shelf, compartment, or restocking question."
        )
        return suggestions

    scopes = {chunk.scope for chunk in chunks if chunk.scope}
    if "global" in scopes:
        suggestions.append("Review global shelf-placement guidelines for chilled stock.")
    if "store" in scopes:
        suggestions.append("Check this store's local compartment and staging policy.")
    suggestions.append("Confirm live inventory quantities in the inventory API.")
    return suggestions


def ask_store_question_service(db: Session, payload: AIAskRequest) -> AIAskResponse:
    store = get_store_by_id(db, payload.store_id)
    if store is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Store {payload.store_id} was not found",
        )

    top_k = payload.top_k or settings.RAG_DEFAULT_TOP_K
    _pg_engine, vector_store = get_vector_store()
    chunks, has_sufficient_context = retrieve_store_context(
        vector_store,
        query=payload.question,
        store_id=payload.store_id,
        top_k=top_k,
    )

    answer, used_llm = generate_grounded_answer(
        question=payload.question,
        store_id=store.id,
        store_name=store.name,
        chunks=chunks,
    )

    retrieval_strategy = (
        "store_scoped_similarity"
        if has_sufficient_context
        else "insufficient_context"
    )

    return AIAskResponse(
        answer=answer,
        store_id=store.id,
        store_name=store.name,
        used_llm=used_llm,
        retrieval_strategy=retrieval_strategy,
        context_chunks=chunks,
        suggestions=_build_suggestions(chunks, has_sufficient_context),
    )
