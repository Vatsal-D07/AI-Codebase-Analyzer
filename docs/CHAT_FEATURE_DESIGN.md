# Chat Feature Design Document

## Overview
Transform the AI Codebase Assistant into an interactive chat platform where users can ask questions about their codebase and receive fast, detailed responses about code structure and flow with an enhanced UI/UX.

## Architecture

### 1. Data Model

#### Chat Session
```
- id: str (UUID)
- repo_id: str (foreign key)
- title: str (auto-generated or user-provided)
- created_at: datetime
- updated_at: datetime
- metadata: dict (context about conversation)
```

#### Chat Message
```
- id: str (UUID)
- session_id: str (foreign key)
- type: Literal["user", "assistant"]
- content: str (message text)
- code_references: list[CodeReference] (files/lines mentioned)
- metadata: dict (tokens, latency, etc.)
- created_at: datetime
```

#### CodeReference
```
- file_path: str
- start_line: int
- end_line: int
- language: str
- code_snippet: str (optional)
- reference_type: str ("direct", "related", "dependency")
```

#### ChatResponse (for enhanced responses)
```
- session_id: str
- message_id: str
- response_type: str ("explanation", "analysis", "summary", "trace")
- main_content: str
- code_sections: list[CodeSection]
- related_files: list[str]
- architecture_notes: str (optional)
- execution_path: list[str] (optional, for tracing)
```

### 2. API Endpoints

#### Chat Session Management
- `POST /api/repos/{repo_id}/chat/sessions` - Create new chat session
- `GET /api/repos/{repo_id}/chat/sessions` - List sessions for a repository
- `GET /api/repos/{repo_id}/chat/sessions/{session_id}` - Get session details with message history
- `DELETE /api/repos/{repo_id}/chat/sessions/{session_id}` - Delete session
- `PATCH /api/repos/{repo_id}/chat/sessions/{session_id}` - Update session (rename, etc.)

#### Chat Messages
- `POST /api/repos/{repo_id}/chat/sessions/{session_id}/messages` - Send message and get response
- `GET /api/repos/{repo_id}/chat/sessions/{session_id}/messages` - Get all messages in session

#### Response Types
- `GET /api/repos/{repo_id}/analyze/structure` - Get codebase structure
- `GET /api/repos/{repo_id}/analyze/flow/{file_path}` - Analyze control flow
- `POST /api/repos/{repo_id}/analyze/dependencies` - Get dependency graph
- `POST /api/repos/{repo_id}/chat/explain` - Detailed code explanation

### 3. Response Format

#### Enhanced Message Response
```json
{
  "id": "msg_123",
  "session_id": "sess_456",
  "type": "assistant",
  "content": "The authentication flow starts in auth.py and uses JWT tokens...",
  "code_sections": [
    {
      "file_path": "app/auth.py",
      "start_line": 45,
      "end_line": 78,
      "snippet": "def authenticate_user(...):",
      "explanation": "Main auth entry point",
      "language": "python"
    }
  ],
  "related_files": [
    "app/models.py",
    "app/utils/jwt.py"
  ],
  "execution_path": [
    "app/auth.py:45",
    "app/utils/jwt.py:12",
    "app/models.py:89"
  ],
  "architecture_notes": "Part of the auth microservice",
  "created_at": "2026-04-22T10:30:00Z"
}
```

### 4. Code Analysis Engine

#### Structure Analysis
- Extract file hierarchy
- Identify modules and packages
- List public APIs/exports
- Detect patterns (MVC, plugins, etc.)

#### Flow Analysis
- Extract function call graphs
- Trace execution paths
- Identify control flow
- Map async operations

#### Context Enrichment
- Match user queries to relevant code
- Expand context with dependencies
- Include related documentation
- Link to architecture diagrams

### 5. Frontend Chat UI/UX

#### Layout Components
1. **Chat Sidebar**
   - Session history with search
   - Session management (new, delete, rename)
   - Quick filters (all, recent, starred)

2. **Chat Main Panel**
   - Message list with scrolling
   - User message styling (right-aligned)
   - Assistant message styling (left-aligned with code blocks)
   - Code reference badges
   - Loading states and streaming

3. **Input Area**
   - Text input with character limit
   - Quick suggestions (try asking about...)
   - Send button with loading state
   - Code context selector (optional)

#### Code Display Components
1. **Inline Code Block**
   - Syntax highlighting
   - Line numbers
   - File path header
   - Copy button
   - "View Full File" link

2. **Code Reference Card**
   - File path with line range
   - Code snippet preview
   - Relationship indicator (direct, related, dependency)
   - Click to navigate

3. **Architecture Visualization**
   - Embedded diagrams in chat
   - Interactive nodes
   - Relationship labels

### 6. Key Features

#### Phase 1 (MVP)
- Chat session creation and management
- Message history persistence
- Basic code context retrieval
- Code reference extraction
- Syntax-highlighted code blocks
- Related file suggestions

#### Phase 2 (Enhanced)
- Message streaming/partial responses
- Code execution path tracing
- Dependency graph visualization
- Advanced search (by pattern, type, etc.)
- Message starring/bookmarking
- Export chat to markdown

#### Phase 3 (Advanced)
- Visual flow diagrams in chat
- Real-time collaboration
- Code diff suggestions
- Integration with IDE
- Voice input/output
- AI learning from conversations

### 7. LLM Integration Strategy

#### Prompt Design
- System prompt with repository context
- User query + retrieved code chunks
- Chat history for continuity
- Dynamic context window management

#### Response Generation
- Structured output (JSON for code sections)
- Streaming for long responses
- Citation generation (file:line_number)
- Error handling and fallbacks

#### Caching Strategy
- Cache repository structure analysis
- Cache common query results
- Invalidate on repository changes
- TTL-based expiration

### 8. Performance Considerations

- Paginated message history
- Lazy-load chat sessions
- Debounce quick suggestions
- Client-side message caching
- Efficient chunk retrieval
- Database indexing on session_id, repo_id

### 9. Security

- Session isolation per repository
- Rate limiting on message creation
- File access validation
- Token-based authentication
- Audit logging for sensitive queries

## Implementation Roadmap

### Week 1: Backend Foundations
- Implement database schema
- Create chat session endpoints
- Build message storage and retrieval
- Implement code reference extraction

### Week 2: Frontend Chat UI
- Create chat interface components
- Implement message display
- Build code block rendering
- Add session management UI

### Week 3: Analysis Engine
- Implement code structure analysis
- Build flow analysis tools
- Create context enrichment
- Integrate with LLM

### Week 4: Polish and Testing
- Response formatting
- Error handling
- E2E testing
- Performance optimization
- Documentation
