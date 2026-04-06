# API Spec

## Base URL

`/api`

## Health

### `GET /health`

Returns service status.

Response:

```json
{
  "status": "ok",
  "environment": "development"
}
```

## Repositories

### `POST /api/repos/upload`

Accepts a zip archive and creates a repository record.

Form fields:

- `name`: optional string
- `archive`: zip file

Response shape:

```json
{
  "id": "repo_x",
  "name": "sample-repo",
  "source_type": "upload",
  "status": "ready",
  "file_count": 10,
   "chunk_count": 24,
   "languages": ["py", "ts"]
}
```

### `POST /api/repos/connect`

Clones a Git repository and creates a repository record.

Body:

```json
{
  "name": "optional-name",
  "git_url": "https://github.com/user/repo.git"
}
```

### `GET /api/repos/{repo_id}`

Returns repository metadata, parsed file inventory, and prepared chunk boundaries.

### `POST /api/repos/{repo_id}/query`

Runs retrieval against prepared repository chunks.

Body:

```json
{
  "query": "how does repository upload work",
  "limit": 5
}
```

### `GET /api/repos/{repo_id}/explain`

Builds a repository summary from indexed files and prepared chunks.

Response shape:

```json
{
  "repo_id": "repo_x",
  "summary": "sample-repo contains 24 indexed files across 4 detected languages...",
  "key_points": [
    "Top languages: python, markdown, json.",
    "Documentation coverage: 6 markdown files indexed."
  ]
}
```

### `POST /api/repos/{repo_id}/debug`

Uses a stack trace to retrieve likely relevant repository chunks.

Body:

```json
{
  "stack_trace": "Traceback ... File \"app/main.py\", line 12, in <module>",
  "limit": 5
}
```

### `GET /api/repos/{repo_id}/architecture`

Builds a lightweight architecture summary and Mermaid-style diagram from the indexed repository structure.

### `GET /api/repos/{repo_id}/smells`

Runs heuristic smell checks across indexed files and returns flagged locations with severities.

Response shape:

```json
{
  "repo_id": "repo_x",
  "query": "how does repository upload work",
  "total_matches": 2,
  "matches": [
    {
      "chunk_id": "app/services/repository_service.py:252-281",
      "path": "app/services/repository_service.py",
      "language": "python",
      "kind": "symbol",
      "start_line": 252,
      "end_line": 281,
      "score": 0.75,
      "preview": "async def create_from_upload..."
    }
  ]
}
```
