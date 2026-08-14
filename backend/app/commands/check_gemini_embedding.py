# Import os so model settings and credentials come from environment variables.
import os

# Import LangChain's Gemini embedding adapter rather than calling Google's SDK directly.
from langchain_google_genai import GoogleGenerativeAIEmbeddings


# Make one real embedding request and print a safe diagnostic summary.
def main() -> None:
    # Stop before creating a client when the secret was not injected into the container.
    if not os.getenv("GOOGLE_API_KEY"):
        # Explain how to fix the configuration without ever printing the secret.
        raise SystemExit(
            "GOOGLE_API_KEY is missing. Add it to backend/.env and recreate the API container."
        )

    # Read the model name with a stable Gemini embedding default.
    model = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-2")
    # Convert the configured vector dimension from environment text into an integer.
    dimensions = int(os.getenv("GEMINI_EMBEDDING_DIMENSIONS", "768"))
    # Construct the LangChain embedding provider using the selected model and dimensions.
    embeddings = GoogleGenerativeAIEmbeddings(
        # Tell the provider which Gemini embedding model to call.
        model=model,
        # Request vectors that will fit a future PostgreSQL vector(768) column.
        output_dimensionality=dimensions,
    )
    # Embed one SmartStore sentence as a query-style vector.
    vector = embeddings.embed_query("Milk belongs in a refrigerated compartment.")

    # Print the model identifier used for the request.
    print(f"Model: {model}")
    # Verify that the provider returned the configured number of numeric values.
    print(f"Dimensions: {len(vector)}")
    # Print only five rounded values so output stays readable and contains no secret.
    print(f"First five values: {[round(value, 6) for value in vector[:5]]}")


# Run main only for python -m execution, while keeping imports side-effect free.
if __name__ == "__main__":
    # Start the live embedding diagnostic.
    main()
