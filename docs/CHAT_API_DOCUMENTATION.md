# Chat API Documentation

## Overview

The Chat API enables interactive conversations about codebases. Users can ask detailed questions about code structure, flow, dependencies, and more, receiving fast, context-aware responses with code references and visual elements.

## Base URL

```
/api/repos/{repo_id}/chat
```

## Authentication

Currently, no authentication is required. This should be implemented before production deployment.

## Session Management

### Create a New Chat Session

**Endpoint:** `POST /api/repos/{repo_id}/chat/sessions`

**Description:** Create a new chat session for a repository.

**Request Body:**
```json
{
  "title": "Optional session title"
}
```

**Response:**
```json
{
  "id": "uuid",
  "repo_id": "repo_123",
  "title": "Chat about authentication",
  "message_count": 0,
  "metadata": {},
  "created_at": "2026-04-22T10:30:00Z",
  "updated_at": "2026-04-22T10:30:00Z"
}
```

**Status Codes:**
- `201 Created` - Session created successfully
- `400 Bad Request` - Invalid request body
- `404 Not Found` - Repository not found

---

### List All Sessions

**Endpoint:** `GET /api/repos/{repo_id}/chat/sessions`

**Description:** Retrieve all chat sessions for a repository.

**Query Parameters:**
- `limit` (optional, default: 50): Maximum number of sessions to return
- `offset` (optional, default: 0): Pagination offset

**Response:**
```json
{
  "repo_id": "repo_123",
  "total_sessions": 5,
  "sessions": [
    {
      "id": "uuid",
      "repo_id": "repo_123",
      "title": "Chat about authentication",
      "message_count": 12,
      "metadata": {},
      "created_at": "2026-04-22T10:30:00Z",
      "updated_at": "2026-04-22T10:45:00Z"
    }
  ]
}
```

---

### Get Session Details

**Endpoint:** `GET /api/repos/{repo_id}/chat/sessions/{session_id}`

**Description:** Retrieve a specific chat session with all its messages.

**Response:**
```json
{
  "id": "uuid",
  "repo_id": "repo_123",
  "title": "Chat about authentication",
  "message_count": 2,
  "metadata": {},
  "created_at": "2026-04-22T10:30:00Z",
  "updated_at": "2026-04-22T10:45:00Z",
  "messages": [
    {
      "id": "msg_1",
      "session_id": "uuid",
      "type": "user",
      "content": "How does authentication work?",
      "code_references": [],
      "metadata": {},
      "created_at": "2026-04-22T10:30:00Z"
    },
    {
      "id": "msg_2",
      "session_id": "uuid",
      "type": "assistant",
      "content": "The authentication...",
      "code_references": [],
      "metadata": {},
      "created_at": "2026-04-22T10:31:00Z"
    }
  ]
}
```

---

### Update Session

**Endpoint:** `PATCH /api/repos/{repo_id}/chat/sessions/{session_id}`

**Description:** Update session properties (e.g., rename).

**Request Body:**
```json
{
  "title": "New session title"
}
```

**Response:**
```json
{
  "id": "uuid",
  "repo_id": "repo_123",
  "title": "New session title",
  "message_count": 2,
  "metadata": {},
  "created_at": "2026-04-22T10:30:00Z",
  "updated_at": "2026-04-22T10:45:00Z"
}
```

---

### Delete Session

**Endpoint:** `DELETE /api/repos/{repo_id}/chat/sessions/{session_id}`

**Description:** Delete a chat session permanently.

**Response:**
```json
{
  "status": "deleted"
}
```

---

## Messages

### Send Message and Get Response

**Endpoint:** `POST /api/repos/{repo_id}/chat/sessions/{session_id}/messages`

**Description:** Send a message to the chat and receive an AI-enhanced response with code analysis.

**Request Body:**
```json
{
  "content": "How does the authentication flow work in this codebase?",
  "context_mode": "auto"
}
```

**Context Modes:**
- `auto` (default): Automatically retrieves relevant code context
- `manual`: Uses only explicitly mentioned files
- `minimal`: Minimal context, faster response

**Response:**
```json
{
  "message": {
    "id": "msg_123",
    "session_id": "sess_456",
    "type": "user",
    "content": "How does the authentication flow work?",
    "code_references": [],
    "metadata": {},
    "created_at": "2026-04-22T10:30:00Z"
  },
  "response": {
    "id": "resp_789",
    "session_id": "sess_456",
    "message_id": "msg_123",
    "response_type": "explanation",
    "content": "The authentication flow starts in auth.py and uses JWT tokens...",
    "code_sections": [
      {
        "file_path": "app/auth.py",
        "start_line": 45,
        "end_line": 78,
        "language": "python",
        "snippet": "def authenticate_user(username, password):\n    # Implementation...",
        "explanation": "Main authentication entry point",
        "reference_type": "direct"
      }
    ],
    "related_files": [
      "app/models.py",
      "app/utils/jwt.py",
      "app/middleware.py"
    ],
    "architecture_notes": "Part of the authentication microservice",
    "execution_path": [
      "app/auth.py:45",
      "app/utils/jwt.py:12",
      "app/models.py:89"
    ],
    "created_at": "2026-04-22T10:31:00Z"
  },
  "session_updated_at": "2026-04-22T10:31:00Z"
}
```

**Response Types:**
- `explanation` - Detailed explanation of how something works
- `analysis` - Analysis of code patterns and structure
- `summary` - Overview of components and their relationships
- `trace` - Execution path and flow through the code

**Status Codes:**
- `200 OK` - Message processed successfully
- `400 Bad Request` - Invalid message content
- `404 Not Found` - Session or repository not found
- `429 Too Many Requests` - Rate limit exceeded

---

## Code Analysis

### Analyze Repository Structure

**Endpoint:** `GET /api/repos/{repo_id}/analyze/structure`

**Description:** Get the overall structure and organization of the repository.

**Response:**
```json
{
  "repo_id": "repo_123",
  "structure": {
    "total_files": 45,
    "languages": ["python", "typescript", "sql"],
    "root_path": "/path/to/repo",
    "file_tree": {
      "app": {
        "auth.py": {
          "size": 2048,
          "language": "python"
        }
      }
    }
  },
  "modules": ["app", "services", "tests"],
  "entry_points": [
    "app/main.py",
    "app/server.py"
  ]
}
```

---

### Analyze Code Flow

**Endpoint:** `GET /api/repos/{repo_id}/analyze/flow?file_path=app/auth.py`

**Description:** Analyze control flow and function calls within a specific file.

**Query Parameters:**
- `file_path` (required): Path to the file to analyze

**Response:**
```json
{
  "repo_id": "repo_123",
  "file_path": "app/auth.py",
  "functions": [
    {
      "name": "authenticate_user",
      "kind": "function",
      "start_line": 45,
      "end_line": 78
    },
    {
      "name": "verify_token",
      "kind": "function",
      "start_line": 80,
      "end_line": 95
    }
  ],
  "call_graph": {
    "authenticate_user": ["verify_token", "hash_password"]
  },
  "control_flow": "Function authenticate_user calls verify_token and hash_password..."
}
```

---

### Analyze Dependencies

**Endpoint:** `POST /api/repos/{repo_id}/analyze/dependencies`

**Description:** Get the dependency graph showing relationships between files and modules.

**Response:**
```json
{
  "repo_id": "repo_123",
  "nodes": [
    {
      "id": "app/main.py",
      "label": "main.py",
      "type": "entry_point",
      "language": "python"
    },
    {
      "id": "app/auth.py",
      "label": "auth.py",
      "type": "file",
      "language": "python"
    }
  ],
  "edges": [
    {
      "source": "app/main.py",
      "target": "app/auth.py",
      "relationship": "imports"
    }
  ],
  "total_dependencies": 12
}
```

---

## Response Types and Fields

### ChatMessage

```typescript
{
  id: string;                    // Unique message ID
  session_id: string;            // Associated session ID
  type: "user" | "assistant";    // Message sender type
  content: string;               // Message text
  code_references: CodeReference[];  // Extracted code references
  metadata: {};                  // Additional metadata
  created_at: string;            // ISO 8601 timestamp
}
```

### ChatResponse

```typescript
{
  id: string;                    // Unique response ID
  session_id: string;            // Associated session ID
  message_id: string;            // Reference to user message
  response_type: string;         // explanation | analysis | summary | trace
  content: string;               // Main response text
  code_sections: CodeSection[];  // Code snippets with explanations
  related_files: string[];       // List of related file paths
  architecture_notes?: string;   // Optional architecture insights
  execution_path: string[];      // Execution trace (if applicable)
  created_at: string;            // ISO 8601 timestamp
}
```

### CodeSection

```typescript
{
  file_path: string;             // Path to the code file
  start_line: number;            // Starting line number
  end_line: number;              // Ending line number
  language: string;              // Programming language
  snippet: string;               // Code excerpt
  explanation: string;           // What this code does
  reference_type: string;        // direct | related | dependency
}
```

---

## Error Handling

### Error Response Format

```json
{
  "detail": "Error message describing what went wrong",
  "status_code": 400
}
```

### Common Errors

| Status | Error | Solution |
|--------|-------|----------|
| 400 | Empty message content | Ensure message content is at least 1 character |
| 404 | Repository not found | Verify the repo_id is correct and repository exists |
| 404 | Session not found | Verify the session_id is correct |
| 429 | Rate limit exceeded | Wait before sending more messages |
| 500 | Internal server error | Retry the request; contact support if persists |

---

## Usage Examples

### Example 1: Create Session and Ask a Question

```python
import requests

API_BASE = "http://localhost:8000"
REPO_ID = "repo_123"

# Create session
session_resp = requests.post(
    f"{API_BASE}/api/repos/{REPO_ID}/chat/sessions",
    json={"title": "Authentication Flow"}
)
session = session_resp.json()
session_id = session["id"]

# Send message
msg_resp = requests.post(
    f"{API_BASE}/api/repos/{REPO_ID}/chat/sessions/{session_id}/messages",
    json={
        "content": "How does user login work?",
        "context_mode": "auto"
    }
)
response = msg_resp.json()
print(response["response"]["content"])
print("Code references:", response["response"]["code_sections"])
```

### Example 2: Get Repository Structure

```python
import requests

API_BASE = "http://localhost:8000"
REPO_ID = "repo_123"

structure_resp = requests.get(
    f"{API_BASE}/api/repos/{REPO_ID}/analyze/structure"
)
structure = structure_resp.json()
print("Modules:", structure["modules"])
print("Entry points:", structure["entry_points"])
```

### Example 3: List All Sessions

```python
import requests

API_BASE = "http://localhost:8000"
REPO_ID = "repo_123"

sessions_resp = requests.get(
    f"{API_BASE}/api/repos/{REPO_ID}/chat/sessions"
)
sessions = sessions_resp.json()
for session in sessions["sessions"]:
    print(f"{session['title']} - {session['message_count']} messages")
```

---

## Rate Limiting

Currently, no rate limiting is implemented. This should be added before production:

- Suggested: 10 requests per second per IP
- Message length: Max 2000 characters
- Session limit: No hard limit, but recommend cleanup of old sessions

---

## Performance Considerations

- **Message Response Time:** ~1-2 seconds (depends on LLM provider)
- **Structure Analysis:** ~500ms per 1000 files
- **Dependency Analysis:** ~1-2 seconds for complex graphs
- **Session Creation:** ~100ms

---

## Future Enhancements

1. **Streaming Responses** - Real-time response streaming
2. **Message Persistence** - Database storage for all messages
3. **Advanced Search** - Full-text search over messages
4. **Message Editing** - Edit and resend messages
5. **Code Diff Suggestions** - Suggest code improvements
6. **IDE Integration** - Direct IDE plugin integration
7. **Collaborative Chats** - Multi-user sessions
8. **Voice I/O** - Voice input and response synthesis

---

## Frontend Integration

The frontend provides a complete chat interface accessible at `/chat?repo_id={repo_id}`.

**Features:**
- Real-time message display with syntax highlighting
- Session history sidebar
- Code reference viewer with copy functionality
- Related files and execution path display
- Architecture insights
- Empty state with helpful suggestions
- Loading states and error handling

---

## Troubleshooting

### Messages not appearing
- Check that the session ID is correct
- Verify the repository ID is valid
- Check browser console for network errors

### Slow responses
- Code structure analysis can take time for large repos
- Consider using `context_mode: "minimal"` for faster responses
- Check API server logs for performance issues

### Code references missing
- Enable `context_mode: "auto"` for automatic context retrieval
- Ensure code files are properly indexed in the repository
- Try rephrasing the question to include file paths

---

## Support

For issues or questions:
1. Check this documentation
2. Review the design document at `docs/CHAT_FEATURE_DESIGN.md`
3. Check API server logs
4. Open an issue on GitHub
