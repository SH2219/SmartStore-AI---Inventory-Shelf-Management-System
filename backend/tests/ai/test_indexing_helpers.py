from app.ai.indexing import (
    content_checksum,
    make_chunk_id,
    make_document_id,
    parse_store_slug_map,
    slugify_store_name,
)
from app.ai.retriever import build_store_filter


def test_slugify_store_name():
    assert slugify_store_name("Demo Store") == "demo-store"
    assert slugify_store_name("  Super-Mart  ") == "super-mart"


def test_parse_store_slug_map():
    assert parse_store_slug_map("demo-store:1,other:2") == {
        "demo-store": 1,
        "other": 2,
    }
    assert parse_store_slug_map("") == {}


def test_stable_ids_and_checksums():
    source = "global/shelf-placement-guidelines.md"
    first_doc = make_document_id(source)
    second_doc = make_document_id(source)
    assert first_doc == second_doc

    chunk_a = make_chunk_id(source, 0, "Milk belongs in cold storage.")
    chunk_b = make_chunk_id(source, 0, "Milk belongs in cold storage.")
    chunk_c = make_chunk_id(source, 0, "Milk belongs elsewhere.")
    assert chunk_a == chunk_b
    assert chunk_a != chunk_c

    assert content_checksum("abc") == content_checksum("abc")
    assert content_checksum("abc") != content_checksum("abcd")


def test_build_store_filter_includes_global_and_store():
    assert build_store_filter(1) == {
        "$or": [
            {"scope": {"$eq": "global"}},
            {
                "$and": [
                    {"scope": {"$eq": "store"}},
                    {"store_id": {"$eq": 1}},
                ]
            },
        ]
    }
