# Import os so the Gemini API key can be checked before client creation.
import os

# Import the LangChain chat-model base type for annotations.
from langchain_core.language_models.chat_models import BaseChatModel

# Import application settings for the configured chat model name.
from app.core.config import settings


# Return True when a live Gemini chat call can be attempted.
def can_use_chat_model() -> bool:
    return bool(os.getenv("GOOGLE_API_KEY"))


# Build the configured Gemini chat model, or raise a clear setup error.
def get_chat_model() -> BaseChatModel:
    if not can_use_chat_model():
        raise RuntimeError(
            "GOOGLE_API_KEY is missing. Add it to backend/.env to enable LLM answers."
        )

    # Import locally so offline/fake environments do not require the adapter at import time.
    from langchain_google_genai import ChatGoogleGenerativeAI

    return ChatGoogleGenerativeAI(
        model=settings.GEMINI_CHAT_MODEL,
        temperature=0.2,
    )
