# Architecture

## Overview

This project is an AI-powered developer platform that ingests a repository, analyzes its structure, indexes code semantically, and exposes tools such as codebase explanation, semantic search, stack trace debugging, architecture visualization, code smell detection, test generation, refactor suggestions, and git history exploration.

## High-Level System

Frontend (Next.js)
-> API and Orchestration (FastAPI)
-> Background Jobs
-> PostgreSQL
-> Vector Store
-> Redis
-> External or local LLM providers

## Core Modules

### Repo Ingestion Module

- accept repository upload or Git URL
- extract or clone repository into workspace storage
- enumerate files and detect language
- prepare content for downstream parsing and chunking

### Code Analysis Engine

- build file inventory
- extract basic symbols and metadata
- prepare chunk boundaries and source references

### Embedding and Vector Module

- generate embeddings for code and docs
- store vectors with metadata
- serve semantic retrieval

### RAG and LLM Engine

- retrieve relevant context
- construct prompts with citations
- generate grounded responses

### AI Tools Layer

- codebase explainer
- semantic code search
- stack trace debugger
- architecture diagram generator
- code smell detector
- test generator
- refactor suggestions
- git time machine

### Backend and Orchestration Layer

- expose APIs
- run background jobs
- track processing state
- cache expensive operations

### Frontend and UX Layer

- dashboard
- repository intake
- chat workspace
- code explorer
- debugger and architecture views

## Provider Strategy

The LLM layer is provider-agnostic.

- default generation provider: OpenRouter
- optional provider: Hugging Face Inference
- future provider: local/self-hosted Ollama or vLLM
- default embeddings for MVP: local sentence-transformers

## Phase 1 Implementation Notes

Current implementation includes:

- monorepo structure
- Next.js frontend shell
- FastAPI backend shell
- repository upload endpoint
- repository clone endpoint
- basic file inventory generation
