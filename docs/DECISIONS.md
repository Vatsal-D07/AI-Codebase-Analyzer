# Decisions

## ADR-001: Use a Monorepo

Status: Accepted

Use one repository for the web app, API, shared contracts, docs, and infrastructure.

## ADR-002: Use Next.js for the Frontend

Status: Accepted

Next.js App Router is the primary frontend stack.

## ADR-003: Use FastAPI for the Backend

Status: Accepted

FastAPI is the orchestration and AI service layer.

## ADR-004: Default to OpenRouter

Status: Accepted

The LLM layer is provider-agnostic, with OpenRouter as the default inference provider and Hugging Face as an optional secondary provider.

## ADR-005: Support User-Supplied API Keys

Status: Accepted

Users can provide their own provider API keys. Keys must never be logged and should be encrypted at rest once persistence is added.

## ADR-006: Use Local Embeddings for MVP

Status: Accepted

Use sentence-transformers for embeddings in early phases to keep retrieval independent from inference provider choice.
