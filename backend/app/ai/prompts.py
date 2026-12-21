# Import LangChain prompt helpers for a reusable grounded template.
from langchain_core.prompts import ChatPromptTemplate

# Import the citation schema so prompt builders stay typed.
from app.schemas.ai import AIRagChunk


# Build the grounded system/user prompt used by the RAG chain.
def build_grounded_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                (
                    "You are SmartStore AI, a store operations assistant. "
                    "Answer ONLY from the provided context chunks. "
                    "If the context is incomplete, say you do not have enough "
                    "information. Never invent inventory quantities, prices, "
                    "compartment names, or store policies that are not present "
                    "in the context. Prefer concise operational guidance."
                ),
            ),
            (
                "human",
                (
                    "Store: {store_name} (id={store_id})\n\n"
                    "Context:\n{context}\n\n"
                    "Question: {question}\n\n"
                    "Answer:"
                ),
            ),
        ]
    )


# Format retrieved chunks into a single prompt-ready context block.
def format_context_chunks(chunks: list[AIRagChunk]) -> str:
    # Return an explicit empty marker so the model sees missing evidence.
    if not chunks:
        return "(no relevant context retrieved)"

    blocks: list[str] = []
    for index, chunk in enumerate(chunks, start=1):
        source = chunk.source or "unknown"
        blocks.append(
            f"[{index}] title={chunk.title} source={source} "
            f"scope={chunk.scope or 'unknown'} score={chunk.score:.4f}\n"
            f"{chunk.content}"
        )
    return "\n\n".join(blocks)


# Build a deterministic no-LLM answer from retrieved evidence.
def build_fallback_answer(chunks: list[AIRagChunk], question: str) -> str:
    if not chunks:
        return (
            "I could not find enough indexed knowledge for this question. "
            "Try rephrasing, or confirm the knowledge base has been indexed."
        )

    lines = [
        "LLM generation is unavailable, so here is the retrieved evidence only.",
        f"Question: {question}",
        "",
        "Relevant knowledge:",
    ]
    for index, chunk in enumerate(chunks, start=1):
        source = chunk.source or "unknown"
        lines.append(f"{index}. ({chunk.title} / {source}) {chunk.content}")
    return "\n".join(lines)
