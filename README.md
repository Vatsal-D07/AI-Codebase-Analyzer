# AI Codebase Assistant

AI-powered developer tooling for understanding, searching, and debugging codebases.

## Phase-Based Delivery

This project is being built one phase at a time.

- Phase 1: Foundation
- Phase 2: Embedding System
- Phase 3: RAG Pipeline
- Phase 4: Core Features
- Phase 5: Advanced Features
- Phase 6: Performance and Scaling
- Phase 7: UI and UX Polish
- Phase 8: Deployment

## Monorepo Layout

```text
apps/
  web/    Next.js frontend
  api/    FastAPI backend
packages/
  shared/ Shared contracts and helpers
docs/     Product, architecture, roadmap, and tracking docs
docker/   Container-related files
scripts/  Local developer scripts
```

## Phase 1 Scope

Phase 1 delivers:

- monorepo and documentation foundation
- basic frontend dashboard for repository intake
- FastAPI backend with health checks and repo ingestion endpoints
- repository metadata capture and basic file parsing

## Local Development

### Web

```bash
cd apps/web
npm install
npm run dev
```

### API

```bash
cd apps/api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Docker Compose

```bash
docker compose up --build
```

## Environment Variables

### Web

- `NEXT_PUBLIC_API_BASE_URL` default: `http://localhost:8000`

### API

- `APP_ENV` default: `development`
- `APP_STORAGE_ROOT` default: `apps/api/storage/repos`
- `OPENROUTER_API_KEY` optional, reserved for later phases
- `HUGGINGFACE_API_KEY` optional, reserved for later phases

## Documentation

- `docs/PRODUCT_REQUIREMENTS.md`
- `docs/ARCHITECTURE.md`
- `docs/AI_PIPELINE.md`
- `docs/ROADMAP.md`
- `docs/TASKS.md`
- `docs/API_SPEC.md`
- `docs/DATA_MODEL.md`
- `docs/DECISIONS.md`
- `docs/CHANGELOG.md`

# AI-Codebase-Analyzer
