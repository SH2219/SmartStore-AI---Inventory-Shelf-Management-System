from langchain_core.documents import Document

from app.ai.prompts import build_fallback_answer, format_context_chunks
from app.ai.retriever import (
    build_store_filter,
    filter_relevant_chunks,
    map_documents_to_rag_chunks,
)
from app.schemas.ai import AIRagChunk


def test_build_store_filter_scopes_global_and_store():
    assert build_store_filter(3)["$or"][1]["$and"][1]["store_id"]["$eq"] == 3


def test_filter_relevant_chunks_applies_max_distance():
    docs = [
        (Document(page_content="close"), 0.2),
        (Document(page_content="far"), 1.9),
    ]
    kept = filter_relevant_chunks(docs, max_distance=1.0)
    assert len(kept) == 1
    assert kept[0][0].page_content == "close"


def test_map_documents_to_rag_chunks():
    results = [
        (
            Document(
                page_content="Milk goes in COLD-A.",
                metadata={
                    "chunk_id": "abc",
                    "source_type": "markdown",
                    "title": "Local Policy",
                    "source": "stores/demo-store/local-policy.md",
                    "scope": "store",
                },
            ),
            0.41,
        )
    ]
    chunks = map_documents_to_rag_chunks(results)
    assert chunks[0].chunk_id == "abc"
    assert chunks[0].source == "stores/demo-store/local-policy.md"
    assert chunks[0].score == 0.41


def test_fallback_answer_without_chunks():
    answer = build_fallback_answer([], "Where is milk?")
    assert "enough indexed knowledge" in answer.lower()


def test_format_context_chunks():
    text = format_context_chunks(
        [
            AIRagChunk(
                chunk_id="1",
                source_type="markdown",
                title="Guidelines",
                content="Keep milk cold.",
                score=0.3,
                source="global/shelf.md",
                scope="global",
            )
        ]
    )
    assert "Keep milk cold." in text
    assert "global/shelf.md" in text
