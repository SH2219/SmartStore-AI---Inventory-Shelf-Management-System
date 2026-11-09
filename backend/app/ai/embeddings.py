# Import os so embedding credentials and model names come from the environment.
import os

# Import the shared LangChain embedding interface type for return annotations.
from langchain_core.embeddings import Embeddings

# Import application settings for provider, model, and dimension configuration.
from app.core.config import settings


# Build the configured embedding service without coupling callers to Gemini.
def get_embedding_service() -> Embeddings:
    # Read the configured vector size once so fake and Gemini paths stay aligned.
    dimensions = settings.GEMINI_EMBEDDING_DIMENSIONS

    # Use deterministic fake vectors for offline tests and Docker dry-runs.
    if settings.EMBEDDING_PROVIDER.lower() == "fake":
        # Import locally so production Gemini startups do not require this helper.
        from langchain_core.embeddings import DeterministicFakeEmbedding

        # Return a deterministic embedding model with the project vector size.
        return DeterministicFakeEmbedding(size=dimensions)

    # Stop early when the Gemini secret is missing from the process environment.
    if not os.getenv("GOOGLE_API_KEY"):
        # Explain how to configure the key without printing any secret value.
        raise RuntimeError(
            "GOOGLE_API_KEY is missing. Add it to backend/.env, or set "
            "EMBEDDING_PROVIDER=fake for offline indexing."
        )

    # Import the Gemini adapter only when a real provider is requested.
    from langchain_google_genai import GoogleGenerativeAIEmbeddings

    # Construct LangChain's Gemini embedding client with the configured model.
    return GoogleGenerativeAIEmbeddings(
        # Select the Gemini embedding model from settings.
        model=settings.GEMINI_EMBEDDING_MODEL,
        # Request vectors that match the PostgreSQL vector column width.
        output_dimensionality=dimensions,
    )
