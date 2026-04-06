# AI Pipeline

## Purpose

This document defines how repository content becomes searchable knowledge and how AI features use that knowledge.

## Pipeline Stages

1. Repository ingestion
2. File filtering and normalization
3. Code chunking
4. Metadata extraction
5. Embedding generation
6. Vector storage
7. Retrieval
8. Prompt construction
9. Response generation

## Current Status

The current implementation covers repository intake and chunk preparation:

- repository upload or clone
- workspace extraction
- basic file filtering
- file inventory capture
- first-pass chunk boundary generation
- lexical retrieval over stored chunks

## Chunking Direction

The current chunker prefers lightweight, reliable boundaries first:

1. Python symbol boundaries for `def`, `async def`, and `class`
2. markdown heading sections
3. bounded line windows as fallback

Later iterations can expand this to:

1. function-level chunks when reliable
2. class-level chunks when reliable
3. section-level chunks for docs and config
4. bounded line windows as fallback

## Retrieval Direction

The current retrieval flow:

- tokenizes the query and chunk text
- scores chunks by query-token overlap
- returns file paths, line ranges, and previews

Later phases will:

- embed code chunks
- retrieve top-k relevant snippets
- cite file paths and line ranges
- shape prompts by tool type
