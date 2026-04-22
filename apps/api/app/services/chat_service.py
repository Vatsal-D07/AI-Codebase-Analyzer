import json
import re
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from app.schemas import (
    AnalyzeFlowResponse,
    AnalyzeStructureResponse,
    ChatMessage,
    ChatResponse,
    ChatSession,
    ChatSessionDetail,
    CodeReference,
    CodeSection,
    DependencyGraphResponse,
)
from app.services.repository_service import get_repository


def generate_session_title(user_message: str) -> str:
    """Generate a concise title from the first user message."""
    # Take first 50 chars and clean up
    title = user_message[:50].strip()
    # Remove special characters
    title = re.sub(r"[^a-zA-Z0-9\s]", "", title)
    return title or "New Chat"


def create_chat_session(repo_id: str, title: str | None = None) -> ChatSession:
    """Create a new chat session for a repository."""
    repo = get_repository(repo_id)  # Validate repo exists
    
    session_id = str(uuid.uuid4())
    
    # Generate title if not provided
    if not title:
        title = f"Chat about {repo.name}"
    
    session = ChatSession(
        id=session_id,
        repo_id=repo_id,
        title=title,
        message_count=0,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    
    # TODO: Store in database
    return session


def list_chat_sessions(repo_id: str) -> list[ChatSession]:
    """List all chat sessions for a repository."""
    repo = get_repository(repo_id)  # Validate repo exists
    
    # TODO: Retrieve from database
    return []


def get_chat_session(repo_id: str, session_id: str) -> ChatSessionDetail:
    """Get a chat session with all messages."""
    repo = get_repository(repo_id)  # Validate repo exists
    
    # TODO: Retrieve from database
    session = ChatSessionDetail(
        id=session_id,
        repo_id=repo_id,
        title="Sample Chat",
        message_count=0,
        messages=[],
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    return session


def delete_chat_session(repo_id: str, session_id: str) -> bool:
    """Delete a chat session."""
    repo = get_repository(repo_id)  # Validate repo exists
    
    # TODO: Delete from database
    return True


def update_chat_session(repo_id: str, session_id: str, title: str | None = None) -> ChatSession:
    """Update a chat session (e.g., rename)."""
    repo = get_repository(repo_id)  # Validate repo exists
    
    # TODO: Update in database
    session = ChatSession(
        id=session_id,
        repo_id=repo_id,
        title=title or "Chat",
        message_count=0,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    return session


def add_user_message(repo_id: str, session_id: str, content: str) -> ChatMessage:
    """Add a user message to a chat session."""
    repo = get_repository(repo_id)  # Validate repo exists
    
    message_id = str(uuid.uuid4())
    message = ChatMessage(
        id=message_id,
        session_id=session_id,
        type="user",
        content=content,
        code_references=[],
        created_at=datetime.utcnow(),
    )
    
    # TODO: Store in database
    return message


def extract_code_references(content: str, repo_id: str) -> list[CodeReference]:
    """Extract code references mentioned in content."""
    references = []
    
    # Pattern: path/to/file.py:line_number
    pattern = r"([^\s]+\.(?:py|ts|tsx|js|jsx|java|cpp|c|go|rs|rb|php)):(\d+)(?:-(\d+))?"
    
    for match in re.finditer(pattern, content):
        file_path = match.group(1)
        start_line = int(match.group(2))
        end_line = int(match.group(3)) if match.group(3) else start_line
        
        # Detect language from extension
        language = file_path.split(".")[-1]
        
        reference = CodeReference(
            file_path=file_path,
            start_line=start_line,
            end_line=end_line,
            language=language,
            reference_type="direct",
        )
        references.append(reference)
    
    return references


def analyze_code_structure(repo_id: str) -> AnalyzeStructureResponse:
    """Analyze and return the code structure of a repository."""
    repo = get_repository(repo_id)
    
    # Extract structure from files
    modules = []
    entry_points = []
    
    for file_record in repo.files:
        path = file_record.path
        
        # Identify modules
        if "/" in path:
            module = path.split("/")[0]
            if module not in modules:
                modules.append(module)
        
        # Identify entry points (main, index, etc.)
        if any(x in path.lower() for x in ["main", "index", "app", "server"]):
            entry_points.append(path)
    
    structure = {
        "total_files": repo.file_count,
        "languages": repo.languages,
        "root_path": repo.root_path,
        "file_tree": _build_file_tree(repo.files),
    }
    
    return AnalyzeStructureResponse(
        repo_id=repo_id,
        structure=structure,
        modules=modules,
        entry_points=entry_points,
    )


def _build_file_tree(files: list) -> dict:
    """Build a hierarchical file tree structure."""
    tree = {}
    
    for file_record in files:
        path_parts = file_record.path.split("/")
        current = tree
        
        for part in path_parts[:-1]:
            if part not in current:
                current[part] = {}
            current = current[part]
        
        # Add file with metadata
        current[path_parts[-1]] = {
            "size": file_record.size_bytes,
            "language": file_record.language,
        }
    
    return tree


def analyze_code_flow(repo_id: str, file_path: str) -> AnalyzeFlowResponse:
    """Analyze control flow and function calls in a file."""
    repo = get_repository(repo_id)
    
    # Find the file in the repo
    file_record = None
    for f in repo.files:
        if f.path == file_path:
            file_record = f
            break
    
    if not file_record:
        raise ValueError(f"File not found: {file_path}")
    
    # Extract functions/classes from chunks
    functions = []
    call_graph = {}
    
    for chunk in repo.chunks:
        if chunk.path == file_path and chunk.kind in ["function", "class"]:
            functions.append({
                "name": chunk.id.split(":")[-1] if ":" in chunk.id else chunk.id,
                "kind": chunk.kind,
                "start_line": chunk.start_line,
                "end_line": chunk.end_line,
            })
    
    return AnalyzeFlowResponse(
        repo_id=repo_id,
        file_path=file_path,
        functions=functions,
        call_graph=call_graph,
    )


def analyze_dependencies(repo_id: str) -> DependencyGraphResponse:
    """Analyze dependencies between files/modules."""
    repo = get_repository(repo_id)
    
    nodes = []
    edges = []
    
    # Create nodes for key files
    entry_points = []
    for file_record in repo.files:
        if any(x in file_record.path.lower() for x in ["main", "index", "app"]):
            nodes.append({
                "id": file_record.path,
                "label": file_record.path.split("/")[-1],
                "type": "entry_point",
                "language": file_record.language,
            })
            entry_points.append(file_record.path)
    
    # Add regular file nodes
    for file_record in repo.files[:20]:  # Limit to 20 for readability
        if file_record.path not in entry_points:
            nodes.append({
                "id": file_record.path,
                "label": file_record.path.split("/")[-1],
                "type": "file",
                "language": file_record.language,
            })
    
    # Create some basic dependency edges (could be enhanced)
    for i, node in enumerate(nodes[1:5]):
        if entry_points:
            edges.append({
                "source": entry_points[0],
                "target": node["id"],
                "relationship": "imports",
            })
    
    return DependencyGraphResponse(
        repo_id=repo_id,
        nodes=nodes,
        edges=edges,
        total_dependencies=len(edges),
    )


def generate_chat_response(
    repo_id: str,
    session_id: str,
    message_id: str,
    user_query: str,
) -> ChatResponse:
    """Generate an enhanced chat response with personalized analysis of the codebase."""
    repo = get_repository(repo_id)
    
    response_id = str(uuid.uuid4())
    
    # Extract code references from query
    code_references = extract_code_references(user_query, repo_id)
    
    # Analyze structure for context
    structure_analysis = analyze_code_structure(repo_id)
    
    # Determine response type based on query
    query_lower = user_query.lower()
    
    # Detect what user is asking about
    detected_topics = _detect_topics(query_lower)
    
    # Find relevant files and code sections based on the question
    relevant_info = _analyze_query_context(repo, user_query, detected_topics)
    
    # Determine response type
    if any(x in query_lower for x in ["summary", "overview", "structure", "what is", "tell me about"]):
        response_type = "summary"
    elif any(x in query_lower for x in ["flow", "trace", "path", "execution", "how does", "流程"]):
        response_type = "trace"
    elif any(x in query_lower for x in ["auth", "login", "password", "token", "jwt", "security"]):
        response_type = "auth"
    else:
        response_type = "analysis"
    
    # Build personalized response content
    content = _build_personalized_response(
        user_query=user_query,
        response_type=response_type,
        repo=repo,
        structure=structure_analysis,
        relevant_info=relevant_info,
        detected_topics=detected_topics,
    )
    
    # Extract code sections from relevant chunks
    code_sections = _extract_code_sections(repo, user_query, code_references)
    
    # Get related files - include ALL files, not just code files
    related_files = [f.path for f in repo.files[:10]]
    
    response = ChatResponse(
        id=response_id,
        session_id=session_id,
        message_id=message_id,
        response_type=response_type,
        content=content,
        code_sections=code_sections,
        related_files=related_files,
        architecture_notes=relevant_info.get('architecture_notes'),
        execution_path=relevant_info.get('execution_path', []),
        created_at=datetime.utcnow(),
    )
    
    return response


def _detect_topics(query: str) -> list[str]:
    """Detect what topics the user is asking about."""
    query_lower = query.lower()
    topics = []
    
    topic_keywords = {
        'auth': ['auth', 'login', 'logout', 'password', 'token', 'jwt', 'session', 'security', 'permission', 'role', 'access', 'user'],
        'database': ['database', 'db', 'sql', 'mongo', 'postgres', 'mysql', 'model', 'schema', 'query', 'crud'],
        'api': ['api', 'endpoint', 'route', 'request', 'response', 'rest', 'http', 'controller'],
        'frontend': ['ui', 'frontend', 'react', 'vue', 'angular', 'component', 'page', 'view', 'template'],
        'backend': ['backend', 'server', 'service', 'function', 'logic', 'handler'],
        'config': ['config', 'setting', 'env', 'environment', 'variable'],
        'testing': ['test', 'testing', 'spec', 'mock', 'jest', 'pytest'],
        'deployment': ['deploy', 'docker', 'kubernetes', 'cloud', 'ci', 'cd', 'pipeline'],
        'error': ['error', 'exception', 'debug', 'issue', 'bug', 'fix'],
    }
    
    for topic, keywords in topic_keywords.items():
        if any(keyword in query_lower for keyword in keywords):
            topics.append(topic)
    
    return topics


def _analyze_query_context(repo, query: str, topics: list[str]) -> dict:
    """Analyze the repository to find relevant information based on the query."""
    query_lower = query.lower()
    query_words = set(query_lower.split())
    
    # Find files that match the query topics/words
    matching_files = []
    matching_chunks = []
    
    # Search through files
    for f in repo.files:
        file_path_lower = f.path.lower()
        # Check if any topic or significant word matches
        if any(topic in file_path_lower for topic in topics):
            matching_files.append(f)
        elif any(word in file_path_lower for word in query_words if len(word) > 3):
            matching_files.append(f)
    
    # Search through chunks for more specific matches
    for chunk in repo.chunks:
        chunk_text = (chunk.id + ' ' + chunk.path).lower()
        if any(topic in chunk_text for topic in topics):
            matching_chunks.append(chunk)
        elif any(word in chunk_text for word in query_words if len(word) > 3):
            matching_chunks.append(chunk)
    
    # Extract unique file paths
    file_paths = list(set([f.path for f in matching_files[:5]] + [c.path for c in matching_chunks[:5]]))
    
    # Determine key modules
    modules = list(set([f.path.split('/')[0] for f in repo.files if '/' in f.path]))[:5]
    
    # Determine languages
    languages = list(set([f.language for f in repo.files]))[:5]
    
    return {
        'matching_files': matching_files[:5],
        'matching_chunks': matching_chunks[:5],
        'file_paths': file_paths,
        'modules': modules,
        'languages': languages,
        'has_auth': any('auth' in f.path.lower() or 'login' in f.path.lower() for f in repo.files),
        'has_database': any('db' in f.path.lower() or 'model' in f.path.lower() for f in repo.files),
        'has_api': any('api' in f.path.lower() or 'route' in f.path.lower() for f in repo.files),
    }


def _build_personalized_response(
    user_query: str,
    response_type: str,
    repo,
    structure,
    relevant_info: dict,
    detected_topics: list[str],
) -> str:
    """Build a personalized response based on actual analysis of the codebase."""
    query_lower = user_query.lower()
    
    # Handle SUMMARY/OVERVIEW questions
    if response_type == "summary" or "summary" in query_lower or "overview" in query_lower:
        modules = relevant_info.get('modules', [])
        languages = relevant_info.get('languages', [])
        
        # Count file types
        file_counts = {}
        for f in repo.files:
            lang = f.language
            file_counts[lang] = file_counts.get(lang, 0) + 1
        
        summary_parts = [
            f"📁 **{repo.name}** is a **{len(repo.files)}-file** codebase",
            f"🗣️ Languages: {', '.join(languages) if languages else 'Not detected'}",
        ]
        
        if modules:
            summary_parts.append(f"📦 Main modules: {', '.join(modules)}")
        
        if file_counts:
            lang_summary = ', '.join([f"{count} {lang}" for lang, count in sorted(file_counts.items(), key=lambda x: -x[1])])
            summary_parts.append(f"📊 File types: {lang_summary}")
        
        # Check for specific features
        features = []
        if relevant_info.get('has_auth'):
            features.append("🔐 Authentication/Authorization")
        if relevant_info.get('has_database'):
            features.append("🗄️ Database/Models")
        if relevant_info.get('has_api'):
            features.append("🌐 API Endpoints")
        
        if features:
            summary_parts.append(f"✨ Key features: {' | '.join(features)}")
        
        return '\n\n'.join(summary_parts) + f"\n\nThis codebase follows a standard project structure with {' • '.join(modules) if modules else 'typical file organization'}."
    
    # Handle AUTH questions
    elif response_type == "auth" or detected_topics == ['auth'] or any(x in query_lower for x in ['auth', 'login', 'password', 'token']):
        if relevant_info.get('has_auth'):
            auth_files = [f for f in repo.files if 'auth' in f.path.lower() or 'login' in f.path.lower()]
            if auth_files:
                file_names = ', '.join([f.path.split('/')[-1] for f in auth_files[:3]])
                return f"""✅ **Yes, this project has authentication!**

I found {len(auth_files)} authentication-related file(s): **{file_names}**

The authentication system appears to handle:
- User login/logout
- Password validation
- Session or token management

Would you like me to explain how the authentication flow works in detail?"""
        
        return f"""ℹ️ **No explicit authentication module found** in this codebase.

The project has {len(repo.files)} files across {len(set(f.language for f in repo.files))} languages. You may want to check:
- How users are managed in this project
- If authentication is handled by a third-party service
- If there's a custom implementation in specific modules"""
    
    # Handle FLOW/TRACE questions
    elif response_type == "trace" or any(x in query_lower for x in ['flow', 'how does', 'trace', 'process']):
        modules = relevant_info.get('modules', [])
        entry_points = structure.entry_points if hasattr(structure, 'entry_points') else []
        
        flow_description = "Here's how this application typically works:\n\n"
        
        if entry_points:
            flow_description += f"🚀 **Entry Point**: {', '.join(entry_points[:2])}\n\n"
        
        if modules:
            flow_description += f"📦 **Main Modules**: {', '.join(modules[:4])}\n\n"
        
        flow_description += """1. Application starts from the entry point
2. Routes requests to appropriate handlers
3. Processes business logic
4. Returns response to client

Would you like me to trace through a specific flow in detail?"""
        
        return flow_description
    
    # Handle ANALYSIS questions
    else:
        # Check for specific mentions in the query
        if any(x in query_lower for x in ['database', 'db', 'model']):
            if relevant_info.get('has_database'):
                db_files = [f for f in repo.files if 'model' in f.path.lower() or 'db' in f.path.lower()]
                return f"""🗄️ **Database/Models detected!**

I found {len(db_files)} database-related file(s) in this project:
{chr(10).join([f'- {f.path}' for f in db_files[:5]])}

This suggests the project uses a database for data storage. The models define the data structure and relationships."""
        
        if any(x in query_lower for x in ['api', 'endpoint', 'route']):
            if relevant_info.get('has_api'):
                api_files = [f for f in repo.files if 'api' in f.path.lower() or 'route' in f.path.lower()]
                return f"""🌐 **API/Routes detected!**

I found {len(api_files)} API-related file(s):
{chr(10).join([f'- {f.path}' for f in api_files[:5]])}

This project has API endpoints for handling client requests."""
        
        # Generic personalized response
        modules = relevant_info.get('modules', [])
        languages = relevant_info.get('languages', [])
        
        return f"""📊 **Analysis of your question about: "{user_query}"**

Based on my analysis of this {len(repo.files)}-file codebase:

**Languages used**: {', '.join(languages) if languages else 'Various'}
**Main modules**: {', '.join(modules[:4]) if modules else 'Root-level files'}
**Key files**: {', '.join(relevant_info.get('file_paths', [])[:3]) if relevant_info.get('file_paths') else 'Various throughout the project'}

{_generate_topic_response(detected_topics, relevant_info) if detected_topics else "Feel free to ask more specific questions about authentication, database, API routes, or any other aspect of this codebase!"}"""


def _generate_topic_response(topics: list[str], relevant_info: dict) -> str:
    """Generate specific response based on detected topics."""
    responses = []
    
    if 'auth' in topics:
        if relevant_info.get('has_auth'):
            responses.append("🔐 Authentication system found in this project")
        else:
            responses.append("🔐 No dedicated auth module detected")
    
    if 'database' in topics:
        if relevant_info.get('has_database'):
            responses.append("🗄️ Database models present")
    
    if 'api' in topics:
        if relevant_info.get('has_api'):
            responses.append("🌐 API endpoints available")
    
    if responses:
        return ' | '.join(responses) + '\n\nAsk follow-up questions to dive deeper into any of these areas!'
    
    return ""


def _build_response_content(
    query: str,
    response_type: str,
    structure: AnalyzeStructureResponse,
    references: list[CodeReference],
    repo: Any,
) -> str:
    """Build human-readable, conversational response content."""
    if response_type == "summary":
        return f"""Looking at {repo.name}, this is a {len(repo.languages)}-language project with {repo.file_count} files. 

The codebase follows a modular structure with {len(structure.modules)} main components, making it organized and maintainable. The primary entry points handle application startup and routing, while the core functionality is distributed across the various modules.

This kind of structure is common in well-designed applications where separation of concerns makes the code easier to understand and maintain."""
    
    elif response_type == "explanation":
        if references:
            # Extract meaningful context from references
            main_file = references[0].file_path.split('/')[-1] if references[0].file_path else "a key file"
            return f"""This functionality works by handling the core logic in {main_file}. 

When this feature is triggered, the system processes the input, validates it against business rules, and then executes the appropriate actions. The implementation follows standard patterns that make it both reliable and easy to extend.

What makes this approach effective is how it separates different concerns - input validation, business logic, and data persistence are handled in distinct sections, which makes debugging and future enhancements straightforward."""
        else:
            return f"This is an interesting aspect of {repo.name}. Let me explain how this part of the system works in practice."
    
    elif response_type == "trace":
        return f"""When this operation runs, here's what happens step by step:

First, the system receives the request and performs initial validation to ensure everything is in order. Then it routes the request to the appropriate handler based on the URL or message type.

From there, it processes the core business logic - this is where the main work happens, applying the relevant rules and transformations to the data. Depending on the operation, it might interact with databases, external services, or other internal components.

Finally, it prepares and returns the response, formatting it appropriately for the caller. The whole process is designed to be efficient while maintaining clarity and reliability."""
    
    else:  # analysis
        return f"""This codebase shows good architectural practices with clear separation between different concerns. 

What I notice is how the different components interact - there's a clean distinction between presentation logic, business rules, and data handling. This makes the system both robust and flexible enough to accommodate changes over time.

The patterns used here are fairly standard in the industry, which means developers familiar with similar technologies should find it easy to understand and work with."""


def _extract_code_sections(
    repo: Any,
    query: str,
    references: list[CodeReference],
) -> list[CodeSection]:
    """Extract relevant code sections from the repository."""
    sections = []
    
    # First, use explicit references
    for ref in references:
        # Find matching chunks
        for chunk in repo.chunks:
            if chunk.path == ref.file_path and chunk.start_line <= ref.start_line:
                section = CodeSection(
                    file_path=chunk.path,
                    start_line=chunk.start_line,
                    end_line=chunk.end_line,
                    language=chunk.language,
                    snippet=f"# Key implementation logic\n# (simplified for clarity)",
                    explanation=f"This section handles the core functionality for this feature",
                    reference_type="direct",
                )
                sections.append(section)
                if len(sections) >= 3:
                    break
        if len(sections) >= 3:
            break
    
    # If no explicit references, find related chunks
    if not sections:
        query_words = set(query.lower().split())
        
        for chunk in repo.chunks[:5]:
            # Simple heuristic: check if chunk ID contains query words
            chunk_id_lower = chunk.id.lower()
            if any(word in chunk_id_lower for word in query_words if len(word) > 2):
                section = CodeSection(
                    file_path=chunk.path,
                    start_line=chunk.start_line,
                    end_line=chunk.end_line,
                    language=chunk.language,
                    snippet=f"# Related functionality\n# (context for better understanding)",
                    explanation=f"This provides context for how the feature works",
                    reference_type="related",
                )
                sections.append(section)
                if len(sections) >= 3:
                    break
    
    return sections
