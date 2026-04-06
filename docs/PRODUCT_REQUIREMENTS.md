# Product Requirements

## Product Vision

Build an AI-native developer platform that helps engineers upload or connect a repository and quickly understand its structure, logic, history, and issues.

## Primary User Story

As a developer, I want to upload or connect a codebase and instantly understand its structure, logic, and issues using AI, so that I can onboard faster, debug efficiently, and improve code quality.

## Core Features

1. Codebase Explainer
2. Semantic Code Search
3. Stack Trace Debugger
4. Architecture Diagram Generator
5. Code Smell Detector
6. Test Generator
7. Refactor Suggestions
8. Git Time Machine

## MVP Scope

The MVP focuses on three flows:

1. Repository ingestion
2. Semantic retrieval
3. Repository-aware AI chat

## Phase 1 Acceptance Criteria

- User can open a dashboard UI
- User can submit a Git URL or upload a repository archive from the UI
- Backend stores repository metadata
- Backend parses a repository into a basic file inventory
- The system exposes health and repository endpoints for the frontend
