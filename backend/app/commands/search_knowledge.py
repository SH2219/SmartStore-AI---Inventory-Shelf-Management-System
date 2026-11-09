# Import argparse so the CLI accepts store, query, and top-k arguments.
import argparse

# Import the store-scoped retriever helper.
from app.ai.retriever import search_knowledge_chunks

# Import the shared vector-store factory.
from app.ai.vector_store import get_vector_store


# Parse command-line arguments for an offline retrieval lab.
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Search indexed SmartStore knowledge without calling a chat model."
    )
    parser.add_argument(
        "--store-id",
        type=int,
        required=True,
        help="Store tenant id used for server-side retrieval filtering.",
    )
    parser.add_argument(
        "--query",
        required=True,
        help="Natural-language question to embed and search.",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="Maximum number of chunks to return.",
    )
    return parser


# Run similarity search and print ranked chunks with citation metadata.
def main() -> None:
    # Parse CLI flags for this offline retrieval command.
    args = build_parser().parse_args()
    # Open the configured PGVectorStore with the active embedding provider.
    _pg_engine, vector_store = get_vector_store()
    # Retrieve ranked chunks for the requested store scope.
    results = search_knowledge_chunks(
        vector_store,
        query=args.query,
        store_id=args.store_id,
        top_k=args.top_k,
    )

    # Show how many chunks matched so empty indexes are obvious.
    print(f"Results: {len(results)}")
    for rank, (document, score) in enumerate(results, start=1):
        metadata = document.metadata
        print("\n---")
        print(
            f"rank={rank} score={score:.4f} scope={metadata.get('scope')} "
            f"store_id={metadata.get('store_id')} source={metadata.get('source')}"
        )
        print(f"title={metadata.get('title')}")
        print(document.page_content)


# Execute only for `python -m app.commands.search_knowledge`.
if __name__ == "__main__":
    main()
