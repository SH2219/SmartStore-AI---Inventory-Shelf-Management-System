import os  # Read container and local environment configuration.
from pathlib import Path  # Convert the configured directory into a filesystem path.

from app.ai.loaders import (
    load_markdown_documents,
)  # Markdown-to-Document loading stage.
from app.ai.splitters import split_documents  # Document-to-chunks splitting stage.


# Execute the offline loading and chunking demonstration.
def main() -> None:
    # Use the configured directory or the path where Docker copies knowledge by default.
    knowledge_dir = Path(os.getenv("KNOWLEDGE_DIR", "/app/knowledge"))
    # Load all Markdown files and attach source/scope metadata.
    documents = load_markdown_documents(knowledge_dir)
    # Split loaded documents into smaller retrieval units.
    chunks = split_documents(documents)

    # Print the exact directory used so path mistakes are immediately visible.
    print(f"Knowledge directory: {knowledge_dir}")
    # Print the number of source documents found by the loader.
    print(f"Documents loaded: {len(documents)}")
    # Print the number of chunks produced by the splitter.
    print(f"Chunks created: {len(chunks)}")

    # Display every chunk so the learner can inspect boundaries and inherited metadata.
    for chunk in chunks:
        # Keep the metadata dictionary in a short local name for readable output code.
        metadata = chunk.metadata
        # Print a visual separator before each chunk.
        print("\n---")
        # Print retrieval metadata without embedding or calling an external model.
        print(
            # Show the processing index and access scope.
            f"chunk={metadata['chunk_index']} scope={metadata['scope']} "
            # Show store filtering information and the portable citation source.
            f"store={metadata.get('store_slug')} source={metadata['source']} "
            # Show the original character position where this chunk started.
            f"start={metadata.get('start_index')}"
        )
        # Print the actual text that will later be embedded and retrieved.
        print(chunk.page_content)


# Run main only when executed as a command, not when imported by tests or other modules.
if __name__ == "__main__":
    # Start the command-line workflow.
    main()
