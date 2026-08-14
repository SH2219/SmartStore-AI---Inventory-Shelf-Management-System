from pathlib import Path  # Build temporary and repository knowledge-directory paths.

from ...app.ai.loaders import load_markdown_documents  # Loading behavior under test.
from ...app.ai.splitters import split_documents  # Splitting behavior under test.


# Verify global and store folder conventions produce correct filtering metadata.
def test_loads_global_and_store_markdown_with_metadata(tmp_path: Path):
    # Create the expected global folder inside pytest's isolated temporary directory.
    global_dir = tmp_path / "global"
    # Create the expected stores/<store-slug> folder structure.
    store_dir = tmp_path / "stores" / "demo-store"
    # Create the global directory and any missing parents.
    global_dir.mkdir(parents=True)
    # Create the store directory and any missing parents.
    store_dir.mkdir(parents=True)
    # Write a minimal global Markdown source file.
    (global_dir / "policy.md").write_text("# Global policy", encoding="utf-8")
    # Write a minimal store-specific Markdown source file.
    (store_dir / "policy.md").write_text("# Store policy", encoding="utf-8")

    # Run the real loader against the isolated test directory.
    documents = load_markdown_documents(tmp_path)

    # Confirm both source files became documents.
    assert len(documents) == 2
    # Confirm the global folder creates global scope metadata.
    assert documents[0].metadata["scope"] == "global"
    # Confirm the stores folder creates store scope metadata.
    assert documents[1].metadata["scope"] == "store"
    # Confirm the nested directory name becomes the store filter value.
    assert documents[1].metadata["store_slug"] == "demo-store"


# Verify chunking creates smaller documents without losing citation metadata.
def test_splits_documents_and_preserves_source_metadata():
    # Locate backend/knowledge relative to this test file instead of the shell working directory.
    knowledge_dir = Path(__file__).parents[2] / "knowledge"
    # Load the real sample knowledge files used by the Docker image.
    documents = load_markdown_documents(knowledge_dir)

    # Use deliberately small chunks so this test proves splitting actually occurs.
    chunks = split_documents(documents, chunk_size=180, chunk_overlap=30)

    # Confirm splitting produced more chunks than original source documents.
    assert len(chunks) > len(documents)
    # Confirm every chunk retains the source needed for citations.
    assert all("source" in chunk.metadata for chunk in chunks)
    # Confirm every chunk records its starting position in the original document.
    assert all("start_index" in chunk.metadata for chunk in chunks)
    # Confirm chunk indices are sequential and deterministic.
    assert [chunk.metadata["chunk_index"] for chunk in chunks] == list(
        range(len(chunks))
    )
