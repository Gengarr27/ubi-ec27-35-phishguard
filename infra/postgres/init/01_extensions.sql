-- PhishGuard
-- PostgreSQL extension initialisation

-- Enable vector storage and similarity search
-- for the future RAG implementation.

CREATE EXTENSION IF NOT EXISTS vector;