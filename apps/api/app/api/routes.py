from fastapi import APIRouter, File, Form, UploadFile

from app.core.config import settings
from app.schemas import (
    AnalyzeFlowResponse,
    AnalyzeStructureResponse,
    ArchitectureResponse,
    ChatSession,
    ChatSessionDetail,
    ConnectRepositoryRequest,
    CreateChatSessionRequest,
    DebugRequest,
    DebugResponse,
    DependencyGraphResponse,
    ExplainResponse,
    ListChatSessionsResponse,
    QueryRequest,
    QueryResponse,
    RefactorResponse,
    RepositoryResponse,
    SendMessageRequest,
    SendMessageResponse,
    SmellResponse,
    TestGenerationResponse,
)
from app.services.repository_service import (
    create_from_git,
    create_from_upload,
    debug_stack_trace,
    explain_repository,
    generate_architecture,
    generate_test_candidates,
    get_repository,
    query_repository,
    scan_code_smells,
    suggest_refactors,
)
from app.services.chat_service import (
    add_user_message,
    analyze_code_flow,
    analyze_code_structure,
    analyze_dependencies,
    create_chat_session,
    delete_chat_session,
    generate_chat_response,
    get_chat_session,
    list_chat_sessions,
    update_chat_session,
)


router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "environment": settings.app_env}


@router.post("/api/repos/upload", response_model=RepositoryResponse)
async def upload_repository(
    archive: UploadFile = File(...),
    name: str | None = Form(default=None),
) -> RepositoryResponse:
    return await create_from_upload(name=name, archive=archive)


@router.post("/api/repos/connect", response_model=RepositoryResponse)
def connect_repository(payload: ConnectRepositoryRequest) -> RepositoryResponse:
    return create_from_git(name=payload.name, git_url=payload.git_url.strip())


@router.get("/api/repos/{repo_id}", response_model=RepositoryResponse)
def fetch_repository(repo_id: str) -> RepositoryResponse:
    return get_repository(repo_id)


@router.post("/api/repos/{repo_id}/query", response_model=QueryResponse)
def query_repo(repo_id: str, payload: QueryRequest) -> QueryResponse:
    return query_repository(repo_id, payload.query, limit=payload.limit)


@router.get("/api/repos/{repo_id}/explain", response_model=ExplainResponse)
def explain_repo(repo_id: str) -> ExplainResponse:
    return explain_repository(repo_id)


@router.post("/api/repos/{repo_id}/debug", response_model=DebugResponse)
def debug_repo(repo_id: str, payload: DebugRequest) -> DebugResponse:
    return debug_stack_trace(repo_id, payload.stack_trace, limit=payload.limit)


@router.get("/api/repos/{repo_id}/architecture", response_model=ArchitectureResponse)
def architecture_repo(repo_id: str) -> ArchitectureResponse:
    return generate_architecture(repo_id)


@router.get("/api/repos/{repo_id}/smells", response_model=SmellResponse)
def smell_repo(repo_id: str) -> SmellResponse:
    return scan_code_smells(repo_id)


@router.get("/api/repos/{repo_id}/refactors", response_model=RefactorResponse)
def refactor_repo(repo_id: str) -> RefactorResponse:
    return suggest_refactors(repo_id)


@router.get("/api/repos/{repo_id}/tests", response_model=TestGenerationResponse)
def test_repo(repo_id: str) -> TestGenerationResponse:
    return generate_test_candidates(repo_id)


# ==================== Chat Feature Routes ====================


@router.post("/api/repos/{repo_id}/chat/sessions", response_model=ChatSession)
def create_session(
    repo_id: str,
    payload: CreateChatSessionRequest,
) -> ChatSession:
    """Create a new chat session for a repository."""
    return create_chat_session(repo_id, title=payload.title)


@router.get("/api/repos/{repo_id}/chat/sessions", response_model=ListChatSessionsResponse)
def list_sessions(repo_id: str) -> ListChatSessionsResponse:
    """List all chat sessions for a repository."""
    sessions = list_chat_sessions(repo_id)
    return ListChatSessionsResponse(
        repo_id=repo_id,
        total_sessions=len(sessions),
        sessions=sessions,
    )


@router.get("/api/repos/{repo_id}/chat/sessions/{session_id}", response_model=ChatSessionDetail)
def fetch_session(repo_id: str, session_id: str) -> ChatSessionDetail:
    """Get a chat session with all messages."""
    return get_chat_session(repo_id, session_id)


@router.delete("/api/repos/{repo_id}/chat/sessions/{session_id}")
def delete_session(repo_id: str, session_id: str) -> dict[str, str]:
    """Delete a chat session."""
    delete_chat_session(repo_id, session_id)
    return {"status": "deleted"}


@router.patch("/api/repos/{repo_id}/chat/sessions/{session_id}", response_model=ChatSession)
def rename_session(
    repo_id: str,
    session_id: str,
    payload: CreateChatSessionRequest,
) -> ChatSession:
    """Update a chat session (e.g., rename)."""
    return update_chat_session(repo_id, session_id, title=payload.title)


@router.post("/api/repos/{repo_id}/chat/sessions/{session_id}/messages", response_model=SendMessageResponse)
def send_message(
    repo_id: str,
    session_id: str,
    payload: SendMessageRequest,
) -> SendMessageResponse:
    """Send a message and get an AI-enhanced response."""
    # Store user message
    user_message = add_user_message(repo_id, session_id, payload.content)
    
    # Generate response
    response = generate_chat_response(
        repo_id,
        session_id,
        user_message.id,
        payload.content,
    )
    
    return SendMessageResponse(
        message=user_message,
        response=response,
        session_updated_at=response.created_at,
    )


@router.get("/api/repos/{repo_id}/analyze/structure", response_model=AnalyzeStructureResponse)
def analyze_structure(repo_id: str) -> AnalyzeStructureResponse:
    """Analyze and return the code structure of a repository."""
    return analyze_code_structure(repo_id)


@router.get("/api/repos/{repo_id}/analyze/flow", response_model=AnalyzeFlowResponse)
def analyze_flow(repo_id: str, file_path: str) -> AnalyzeFlowResponse:
    """Analyze control flow and function calls in a file."""
    return analyze_code_flow(repo_id, file_path)


@router.post("/api/repos/{repo_id}/analyze/dependencies", response_model=DependencyGraphResponse)
def analyze_deps(repo_id: str) -> DependencyGraphResponse:
    """Analyze dependencies between files/modules."""
    return analyze_dependencies(repo_id)
