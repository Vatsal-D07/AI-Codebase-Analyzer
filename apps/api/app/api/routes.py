from fastapi import APIRouter, File, Form, UploadFile

from app.core.config import settings
from app.schemas import ArchitectureResponse, ConnectRepositoryRequest, DebugRequest, DebugResponse, ExplainResponse, QueryRequest, QueryResponse, RefactorResponse, RepositoryResponse, SmellResponse, TestGenerationResponse
from app.services.repository_service import create_from_git, create_from_upload, debug_stack_trace, explain_repository, generate_architecture, generate_test_candidates, get_repository, query_repository, scan_code_smells, suggest_refactors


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
