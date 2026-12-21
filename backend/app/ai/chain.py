# Import the grounded prompt helpers.
from app.ai.chat_model import can_use_chat_model, get_chat_model
from app.ai.prompts import (
    build_fallback_answer,
    build_grounded_prompt,
    format_context_chunks,
)

# Import citation schema used as chain input.
from app.schemas.ai import AIRagChunk


# Normalize Gemini/LangChain message content into plain text.
def _normalize_message_content(content) -> str:
    # Most models return a simple string.
    if isinstance(content, str):
        return content.strip()

    # Newer Gemini responses may return a list of typed content blocks.
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict):
                text = block.get("text")
                if text:
                    parts.append(str(text))
            else:
                text = getattr(block, "text", None)
                if text:
                    parts.append(str(text))
        return "\n".join(part for part in parts if part).strip()

    return str(content).strip()


# Run retrieve-then-generate once, with a safe no-LLM fallback.
def generate_grounded_answer(
    *,
    question: str,
    store_id: int,
    store_name: str,
    chunks: list[AIRagChunk],
) -> tuple[str, bool]:
    # When retrieval found nothing useful, never invent an answer.
    if not chunks:
        return (
            "I do not have enough indexed context to answer that for this store.",
            False,
        )

    # Prefer a deterministic evidence summary when Gemini is not configured.
    if not can_use_chat_model():
        return build_fallback_answer(chunks, question), False

    try:
        # Compose the grounded prompt with store metadata and retrieved chunks.
        prompt = build_grounded_prompt()
        model = get_chat_model()
        chain = prompt | model
        result = chain.invoke(
            {
                "store_name": store_name,
                "store_id": store_id,
                "context": format_context_chunks(chunks),
                "question": question,
            }
        )
        # LangChain chat models usually return an AIMessage with `.content`.
        answer = _normalize_message_content(getattr(result, "content", None) or result)
        if not answer:
            return build_fallback_answer(chunks, question), False
        return answer, True
    except Exception:
        # Provider outages should degrade gracefully instead of crashing the API.
        return build_fallback_answer(chunks, question), False
