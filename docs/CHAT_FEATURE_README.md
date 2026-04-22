# AI Codebase Chat Feature

An interactive chat interface that lets developers ask questions about their codebase and receive fast, detailed responses with code structure and flow analysis.

## 🚀 Quick Start

### For Users

1. **Load a Repository**
   - Go to the dashboard
   - Upload a ZIP file or provide a Git URL
   - Wait for indexing to complete

2. **Open Chat**
   - Click "Chat with Code" button
   - Start asking questions about your code

3. **Explore Results**
   - View explanations with code references
   - Click code sections to see context
   - Use session sidebar to manage conversations

### For Developers

```bash
# Install dependencies
cd apps/web && npm install
cd apps/api && pip install -r requirements.txt

# Run development servers
# Terminal 1 - Backend
cd apps/api && python -m uvicorn app.main:app --reload

# Terminal 2 - Frontend
cd apps/web && npm run dev

# Navigate to http://localhost:3000/chat?repo_id=<repo_id>
```

## 📋 Features

### Chat Interface
- 💬 **Real-time chat** with code analysis
- 📝 **Message history** with session management
- 🔍 **Smart code references** extracted from queries
- 📄 **Code snippets** with syntax highlighting
- 🔗 **Related files** and dependencies
- 📊 **Execution paths** for flow analysis
- 🏗️ **Architecture insights** in responses

### Session Management
- Create multiple chat sessions
- Search and filter sessions
- Rename sessions for organization
- Delete sessions when done
- Session persistence and history

### Code Analysis
- Repository structure analysis
- Module and entry point detection
- Code flow and execution path tracing
- Dependency graph visualization
- Function and class extraction
- Language-agnostic processing

### Smart Responses
- **Explanation**: How something works
- **Analysis**: Code patterns and insights
- **Summary**: System overview
- **Trace**: Execution flow and paths

## 📚 Documentation

### User Guides
- **[Quick Start Guide](docs/CHAT_QUICK_START.md)** - Get started in minutes
- **[Feature Design](docs/CHAT_FEATURE_DESIGN.md)** - Detailed architecture

### Developer Documentation
- **[API Documentation](docs/CHAT_API_DOCUMENTATION.md)** - Complete API reference
- **[Implementation Summary](docs/IMPLEMENTATION_SUMMARY.md)** - What was built

## 🏗️ Architecture

### Backend (FastAPI)
```
POST /api/repos/{repo_id}/chat/sessions                 # Create session
GET  /api/repos/{repo_id}/chat/sessions                 # List sessions
GET  /api/repos/{repo_id}/chat/sessions/{session_id}    # Get session
POST /api/repos/{repo_id}/chat/sessions/{session_id}/messages  # Send message
GET  /api/repos/{repo_id}/analyze/structure             # Analyze structure
GET  /api/repos/{repo_id}/analyze/flow?file_path=...    # Analyze flow
POST /api/repos/{repo_id}/analyze/dependencies          # Get dependencies
```

### Frontend (React/Next.js)
- `ChatInterface` - Main chat window
- `CodeBlockViewer` - Syntax-highlighted code display
- `ChatSidebar` - Session management
- `Chat Page` - Full-page chat interface

### Data Models
- `ChatSession` - Conversation metadata
- `ChatMessage` - Individual messages
- `ChatResponse` - Enhanced responses with analysis
- `CodeSection` - Code snippets with context
- `CodeReference` - File references

## 🎯 Use Cases

### Onboarding New Developers
```
Question: "What's the structure of this codebase?"
Response: Modules, entry points, and file organization
Question: "How does authentication work?"
Response: Detailed explanation with code references
```

### Code Understanding
```
Question: "Trace the execution path of user login"
Response: Step-by-step execution with functions involved
Question: "What are the dependencies of app/auth.py?"
Response: Import graph and module relationships
```

### Debugging
```
Question: "Where is the user validation logic?"
Response: File paths with line numbers and code
Question: "Show me the flow from API endpoint to database"
Response: Execution path with all intermediate steps
```

### Architecture Review
```
Question: "What's the system architecture?"
Response: Modules, relationships, and entry points
Question: "Are there any circular dependencies?"
Response: Dependency analysis with warnings
```

## 📊 Response Structure

### Example Response
```json
{
  "message": {
    "id": "msg_123",
    "content": "How does authentication work?",
    "type": "user"
  },
  "response": {
    "response_type": "explanation",
    "content": "The authentication flow starts in auth.py...",
    "code_sections": [
      {
        "file_path": "app/auth.py",
        "start_line": 45,
        "end_line": 78,
        "snippet": "def authenticate_user(...): ...",
        "explanation": "Main authentication entry point",
        "reference_type": "direct"
      }
    ],
    "related_files": ["app/models.py", "app/utils/jwt.py"],
    "execution_path": ["app/auth.py:45", "app/utils/jwt.py:12"],
    "architecture_notes": "Part of authentication service"
  }
}
```

## 🔧 Configuration

### Environment Variables

#### Frontend (apps/web/.env.local)
```
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

#### Backend (apps/api/.env)
```
APP_ENV=development
APP_STORAGE_ROOT=apps/api/storage/repos
OPENROUTER_API_KEY=your_key  # For Phase 2+
HUGGINGFACE_API_KEY=your_key  # For Phase 2+
```

## 🚀 Performance

| Operation | Time | Notes |
|-----------|------|-------|
| Create session | ~100ms | Quick operation |
| Send message | ~500ms | Without LLM integration |
| Analyze structure | ~500ms | Per 1000 files |
| Analyze flow | ~300ms | Per file |
| List sessions | ~50ms | Paginated |

## 📱 Responsive Design

- **Desktop**: Full-featured chat with sidebar
- **Tablet**: Split layout with scrollable content
- **Mobile**: Stack layout with collapsible sidebar

## 🔐 Security Considerations

- Session isolation per repository
- Input validation on all endpoints
- Rate limiting recommended
- File access validation
- No authentication required (add before production)

## 🧪 Testing

### Unit Tests
```bash
cd apps/api && pytest tests/
cd apps/web && npm test
```

### Integration Tests
```bash
# Test full chat flow
pytest tests/integration/test_chat_flow.py
```

### Manual Testing
```bash
# Upload a repository
# Create a new chat session
# Send various test messages
# Verify code references
# Test all response types
```

## 🔄 Data Flow

```
User Query
    ↓
Extract Code References (regex patterns)
    ↓
Query Repository Index
    ↓
Analyze Code Structure
    ↓
Generate Enhanced Response
    ↓
Extract Relevant Code Sections
    ↓
Format with Metadata
    ↓
Return to Frontend
    ↓
Render with Syntax Highlighting
```

## 🎨 UI Components

### ChatInterface
- Message display area (scrollable)
- Code block viewer with syntax highlighting
- Input area with keyboard shortcuts
- Loading states and animations

### CodeBlockViewer
- File path header with line numbers
- Reference type badge
- Copy button
- Syntax highlighting
- Explanation text

### ChatSidebar
- Session list with search
- Create new session button
- Delete session functionality
- Active session highlighting
- Message count display

## 📈 Future Enhancements

### Phase 2: LLM Integration
- [ ] OpenRouter API integration
- [ ] Prompt engineering
- [ ] Streaming responses
- [ ] Token counting

### Phase 3: Advanced Features
- [ ] Vector embeddings and semantic search
- [ ] Message editing and versioning
- [ ] Export to markdown
- [ ] IDE plugin integration
- [ ] Real-time collaboration

### Phase 4: Database
- [ ] PostgreSQL persistence
- [ ] Message history backup
- [ ] Analytics and logging
- [ ] Search indexing

### Phase 5: Production
- [ ] Authentication and authorization
- [ ] Rate limiting
- [ ] Caching layer (Redis)
- [ ] Monitoring and alerts
- [ ] API documentation portal

## 🐛 Troubleshooting

### Chat not responding
1. Check if backend is running on port 8000
2. Verify repository is loaded
3. Check browser console for errors
4. Check API server logs

### Code references not showing
1. Enable "auto" context mode
2. Ensure repository is indexed
3. Try being more specific in questions
4. Include file paths in queries

### Slow responses
1. Large repositories may take longer
2. Try "minimal" context mode for faster responses
3. Check API server performance
4. Consider splitting large repos

### Session not saving
1. Refresh to verify persistence
2. Check browser local storage
3. Try creating new session
4. Check browser console

## 📞 Support

### Getting Help
1. Check [Quick Start Guide](docs/CHAT_QUICK_START.md)
2. Read [API Documentation](docs/CHAT_API_DOCUMENTATION.md)
3. Review [Feature Design](docs/CHAT_FEATURE_DESIGN.md)
4. Check existing issues on GitHub
5. Create a new issue with details

### Reporting Bugs
```
Include:
- Repository type and size
- Question asked
- Expected vs actual response
- Browser console errors
- API server logs
```

## 📄 File Structure

```
apps/
├── api/
│   └── app/
│       ├── services/
│       │   └── chat_service.py          # Chat logic
│       ├── api/
│       │   └── routes.py                # Chat endpoints
│       └── schemas.py                   # Chat models
└── web/
    └── app/
        ├── chat/
        │   ├── page.tsx                 # Chat page
        │   └── chat.css                 # Chat styles
        └── components/
            ├── chat-interface.tsx       # Chat UI
            ├── chat-interface.css
            ├── code-block-viewer.tsx    # Code display
            ├── code-block-viewer.css
            ├── chat-sidebar.tsx         # Sessions
            └── chat-sidebar.css

docs/
├── CHAT_FEATURE_DESIGN.md               # Architecture
├── CHAT_API_DOCUMENTATION.md            # API reference
├── CHAT_QUICK_START.md                  # User guide
└── IMPLEMENTATION_SUMMARY.md            # What was built
```

## 🤝 Contributing

1. Follow existing code style
2. Add tests for new features
3. Update documentation
4. Test on multiple browsers
5. Submit pull request

## 📝 License

Part of the AI Codebase Assistant project.

## 🎓 Learning Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev)
- [Next.js Documentation](https://nextjs.org)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- [Pydantic Documentation](https://docs.pydantic.dev/)

---

**Ready to chat with your code?** Start by uploading a repository and clicking "Chat with Code"! 🚀

For questions or feedback, see the [Quick Start Guide](docs/CHAT_QUICK_START.md) or the [API Documentation](docs/CHAT_API_DOCUMENTATION.md).
