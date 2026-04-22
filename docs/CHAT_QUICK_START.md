# Chat Feature Quick Start Guide

## What is the Chat Feature?

The Chat Feature transforms the AI Codebase Assistant into an interactive platform where you can:

- Ask detailed questions about your codebase
- Get context-aware responses with code references
- Understand code flow and architecture
- Explore dependencies and relationships
- View code snippets with explanations
- Maintain conversation history in sessions

## Getting Started

### 1. Upload or Connect a Repository

Start from the main dashboard:
1. Click "Explore Workspace"
2. Upload a repository ZIP file or provide a Git URL
3. Wait for indexing to complete (you'll see file count and chunk count)

### 2. Open the Chat Interface

Once a repository is loaded:
1. Click the **"Chat with Code"** button in the top right
2. A new chat session will be created automatically
3. You're ready to start asking questions!

### 3. Ask Your First Question

Example questions you can ask:

```
"How does authentication work in this codebase?"
"What are the main entry points?"
"Show me the file structure"
"Explain the data flow in the user module"
"What dependencies does app.py have?"
```

## Chat Interface Overview

### Left Sidebar - Session History
- **View all conversations** for this repository
- **Search sessions** by name
- **Create new sessions** with the + button
- **Delete old sessions** with the ✕ button
- Click any session to view or continue the conversation

### Main Panel - Chat Window
- **User messages** appear on the right (blue)
- **Assistant responses** appear on the left (white)
- Messages include:
  - **Main explanation** of your question
  - **Code sections** with file paths and line numbers
  - **Related files** for further exploration
  - **Execution path** (for flow-related questions)
  - **Architecture notes** for system insights

### Code References
Each code section in a response shows:
- **File path** and **line numbers**
- **Reference type** (direct, related, or dependency)
- **Code snippet** with syntax highlighting
- **Explanation** of what the code does
- **Copy button** to copy the code
- **View button** to navigate to the full file

## Quick Tips

### 1. Specific Questions Get Better Answers
Instead of: "Tell me about the code"
Try: "How does the JWT token validation work in the authentication module?"

### 2. Reference Files in Questions
The chat understands file paths and line numbers:
- "What does authenticate_user in app/auth.py do?"
- "Trace the flow from app/main.py to database queries"

### 3. Use Different Query Types
- **Structure**: "Show me the module organization"
- **Flow**: "Trace the execution path of user login"
- **Dependencies**: "What does app/auth.py depend on?"
- **Architecture**: "Explain the system architecture"

### 4. Session Management
- **Create new sessions** for different topics
- **Search sessions** to find previous conversations
- **Delete sessions** you no longer need
- Sessions are saved permanently until deleted

### 5. Context Modes
When sending messages, you can set context:
- **Auto** (default): Smart context retrieval
- **Minimal**: Faster responses, less context
- **Manual**: Only use explicitly mentioned files

## Response Types

The assistant provides different response types:

### Explanation
```
Used for: How does X work? Explain Y...
Includes: Detailed explanation + code sections
```

### Analysis
```
Used for: General code questions and patterns
Includes: Code analysis + related files + insights
```

### Summary
```
Used for: Structure and architecture questions
Includes: System overview + modules + entry points
```

### Trace
```
Used for: Flow and execution path questions
Includes: Step-by-step execution path + functions involved
```

## Advanced Features

### 1. Analyze Repository Structure
Ask: "What's the structure of this codebase?"
Response includes:
- All detected modules
- Entry points (main files)
- Languages used
- File organization

### 2. Analyze Code Flow
Ask: "Show me how data flows from X to Y"
Response shows:
- Function calls involved
- Parameter passing
- Return values
- Execution steps

### 3. View Dependencies
Ask: "What are the dependencies for this module?"
Response includes:
- Import graph
- Module relationships
- Circular dependency warnings
- Integration points

## Common Workflows

### Workflow 1: Understanding a New Codebase
1. Create new session: "Getting Started"
2. Ask: "What is the structure of this project?"
3. Ask: "What are the main entry points?"
4. Ask: "How are different modules connected?"
5. Ask about specific flows: "How does authentication work?"

### Workflow 2: Debugging an Issue
1. Create new session: "Bug Investigation"
2. Ask: "Where is user authentication handled?"
3. Ask: "Trace the execution path of login"
4. Ask: "What files are involved in JWT validation?"
5. Ask for specific function implementation

### Workflow 3: Code Review
1. Create new session: "Code Review"
2. Ask: "What are potential code smells in this module?"
3. Ask: "Are there any anti-patterns used?"
4. Ask: "How can this function be improved?"
5. Ask: "What's the architecture of this service?"

### Workflow 4: Onboarding New Developers
1. Create session: "Onboarding"
2. Share session with team member
3. Ask: "Explain the high-level architecture"
4. Ask: "What are the key files to understand?"
5. Ask: "How should new features be added?"

## Limitations

### Current Version (MVP)
- Responses are generated without LLM (mock responses)
- No persistent database storage yet
- No multi-user collaboration
- No voice input/output
- Limited to code analysis, not execution

### Coming Soon
- LLM integration for AI-powered responses
- Message persistence in database
- Advanced search and filtering
- Message editing and versioning
- Export conversations to markdown
- IDE plugin integration
- Real-time collaboration

## Troubleshooting

### Chat window is empty
1. Make sure a repository is loaded
2. Try creating a new session
3. Check browser console for errors

### Getting generic responses
1. Be more specific in your question
2. Include file names or function names
3. Try using keywords: "flow", "explain", "how", "trace"

### Code references not showing
1. Enable "auto" context mode
2. Ensure repository is fully indexed
3. Try rephrasing with more specific file paths

### Session not saving
1. Refresh the page to verify session persists
2. Check browser local storage isn't full
3. Try creating a new session

## Best Practices

### 1. Structure Your Questions
Good: "How does the payment processing flow work in the checkout module?"
Better: "Trace the execution path from app/checkout/handler.py when process_payment() is called"

### 2. Use Specific Context
Include:
- File paths (app/auth.py)
- Function names (authenticate_user)
- Line numbers (lines 45-78)
- Module names (authentication service)

### 3. Build on Previous Questions
Session history helps context:
1. Ask about structure
2. Ask about specific modules
3. Ask about specific functions
4. Ask about implementation details

### 4. Create Multiple Sessions
Organize by topic:
- "Architecture Overview"
- "Authentication Flow"
- "Database Integration"
- "API Design"

### 5. Iterate and Refine
If responses are generic:
1. Ask follow-up questions
2. Reference specific code
3. Ask for specific aspects (performance, security, etc.)
4. Request deeper explanations

## Keyboard Shortcuts

- **Enter** - Send message
- **Shift + Enter** - New line in message
- **Escape** - Clear current message (coming soon)
- **Ctrl/Cmd + K** - Search sessions (coming soon)

## Keyboard Commands

Use special prefixes in messages:

```
/structure - Get repository structure
/flow <file> - Analyze file flow
/deps - Get dependency graph
/search <query> - Search code
```

## Support and Feedback

### Report Issues
- Found a bug? Open an issue on GitHub
- Have feature suggestions? Create a discussion

### Common Issues

**Q: How long do responses take?**
A: Usually 1-2 seconds. Depends on code size and LLM latency.

**Q: Can I share a chat session?**
A: Not yet, but coming soon! You can export to markdown for now.

**Q: Are my chats private?**
A: Yes, stored locally by default. Self-hosted instances are fully private.

**Q: Can I use this with large codebases?**
A: Yes! The system handles 1000+ files. Performance depends on your LLM provider.

---

## Next Steps

1. **Load a repository** from the dashboard
2. **Create a new chat session**
3. **Ask about the codebase**
4. **Explore code references** in responses
5. **Continue the conversation** with follow-up questions

Happy chatting! 🚀
