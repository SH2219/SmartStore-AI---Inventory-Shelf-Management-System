# Import Path so filesystem paths are handled consistently on Windows and Linux.
from pathlib import Path

# Import LangChain's standard container for text plus searchable metadata.
from langchain_core.documents import Document


# Convert every Markdown file under one knowledge directory into a LangChain Document.
def load_markdown_documents(knowledge_dir: Path) -> list[Document]:
    # Start an empty collection that will hold the loaded LangChain documents.
    documents: list[Document] = []

    # Find Markdown files recursively and sort them for deterministic output and tests.
    for path in sorted(knowledge_dir.rglob("*.md")):
        # Remove the machine-specific base directory from the source path.
        relative_path = path.relative_to(knowledge_dir)
        # Split the relative path into directory and filename components.
        path_parts = relative_path.parts
        # Use the first directory to identify global versus store-specific knowledge.
        scope = path_parts[0] if path_parts else "unknown"
        # Capture the store folder name only for paths shaped like stores/<store>/<file>.
        store_slug = (
            path_parts[1] if scope == "stores" and len(path_parts) > 2 else None
        )

        # Add one normalized LangChain Document for the current Markdown file.
        documents.append(
            # Document keeps the searchable text and its filtering/citation metadata together.
            Document(
                # Read Unicode text explicitly so behavior is identical across environments.
                page_content=path.read_text(encoding="utf-8"),
                # Metadata survives chunking and later becomes retrieval filters and citations.
                metadata={
                    # Store a portable forward-slash source path instead of an absolute host path.
                    "source": relative_path.as_posix(),
                    # Record the loader type so future PDF and CSV loaders can coexist.
                    "source_type": "markdown",
                    # Normalize the folder name into the two supported access scopes.
                    "scope": "store" if scope == "stores" else "global",
                    # Keep the store identifier available for server-enforced retrieval filtering.
                    "store_slug": store_slug,
                    # Derive a readable title from a filename like local-policy.md.
                    "title": path.stem.replace("-", " ").title(),
                },
            )
        )

    # Return every loaded document to the chunking or indexing stage.
    return documents
