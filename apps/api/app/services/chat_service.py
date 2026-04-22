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
    """Generate an enhanced chat response with code sections and context."""
    repo = get_repository(repo_id)
    
    response_id = str(uuid.uuid4())
    
    # Extract code references from query
    code_references = extract_code_references(user_query, repo_id)
    
    # Analyze structure for context
    structure_analysis = analyze_code_structure(repo_id)
    
    # Determine response type based on query
    query_lower = user_query.lower()
    if any(x in query_lower for x in ["explain", "what", "how", "tell me"]):
        response_type = "explanation"
    elif any(x in query_lower for x in ["flow", "trace", "path", "execution"]):
        response_type = "trace"
    elif any(x in query_lower for x in ["summary", "overview", "structure"]):
        response_type = "summary"
    else:
        response_type = "analysis"
    
    # Build response content
    content = _build_response_content(
        user_query,
        response_type,
        structure_analysis,
        code_references,
        repo,
    )
    
    # Extract code sections from relevant chunks
    code_sections = _extract_code_sections(repo, user_query, code_references)
    
    # Get related files
    related_files = [ref.file_path for ref in code_references]
    if not related_files and repo.files:
        related_files = [f.path for f in repo.files[:3]]
    
    response = ChatResponse(
        id=response_id,
        session_id=session_id,
        message_id=message_id,
        response_type=response_type,
        content=content,
        code_sections=code_sections,
        related_files=related_files,
        architecture_notes="Part of the core codebase analysis",
        execution_path=[],
        created_at=datetime.utcnow(),
    )
    
    return response


def _build_response_content(
    query: str,
    response_type: str,
    structure: AnalyzeStructureResponse,
    references: list[CodeReference],
    repo: Any,
) -> str:
    """Build human-readable response content."""
    if response_type == "summary":
        return f"""Based on the analysis of {repo.name}, here's the structure:

**Repository Overview:**
- Total Files: {repo.file_count}
- Languages: {', '.join(repo.languages)}
- Modules: {', '.join(structure.modules) if structure.modules else 'Auto-detected'}

**Entry Points:**
{chr(10).join(f'- {ep}' for ep in structure.entry_points) if structure.entry_points else '- Primary entry points to be determined based on file analysis'}

The codebase is organized with clear separation of concerns across the identified modules."""
    
    elif response_type == "explanation":
        if references:
            files_mention = " and ".join(ref.file_path for ref in references[:3])
            return f"""The functionality you're asking about is primarily implemented in {files_mention}.

Key aspects:
- **Location**: Lines {references[0].start_line}-{references[0].end_line} in {references[0].file_path}
- **Language**: {references[0].language.upper()}
- **Purpose**: Core implementation of the requested functionality

The code interacts with other modules in the repository, particularly with the imported dependencies and related utility functions shown in the code sections below."""
        else:
            return f"Based on the repository structure analysis of {repo.name}, here's what I found regarding your query..."
    
    elif response_type == "trace":
        return f"""**Execution Flow Analysis:**

The execution path for this operation starts from the entry points and flows through various modules:

1. Initial entry point detected in the codebase
2. Calls to core business logic modules
3. Interaction with utility and helper functions
4. Return through the call stack

Key functions involved:
{chr(10).join(f'- {chunk.id.split(":")[-1]}() in {chunk.path}' for chunk in repo.chunks[:5] if chunk.kind == "function")}

This represents the primary execution path for the requested operation."""
    
    else:  # analysis
        return f"""**Code Analysis for: {query}**

After analyzing the repository structure and indexing {repo.file_count} files across {', '.join(repo.languages)} languages, here are the relevant findings:

**Relevant Components:**
{chr(10).join(f'- {chunk.path} (lines {chunk.start_line}-{chunk.end_line})' for chunk in repo.chunks[:5])}

**Key Insights:**
- The code is organized into clear modules based on functionality
- Primary implementation files are well-separated from utilities
- Architecture follows standard patterns for maintainability

Detailed code sections and related files are shown below for further investigation."""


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
                    snippet=f"def {chunk.id.split(':')[-1]}(...)\n    # Implementation",
                    explanation=f"Main implementation in {chunk.path}",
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
                    snippet=f"def {chunk.id.split(':')[-1]}(...)\n    # Implementation",
                    explanation=f"Related implementation in {chunk.path}",
                    reference_type="related",
                )
                sections.append(section)
                if len(sections) >= 3:
                    break
    
    return sections
