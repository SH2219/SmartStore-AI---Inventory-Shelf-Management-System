-- Enable pgvector once when PostgreSQL initializes a fresh Docker volume.
CREATE EXTENSION IF NOT EXISTS vector;
