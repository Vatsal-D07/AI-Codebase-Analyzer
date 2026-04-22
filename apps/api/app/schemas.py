from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ConnectRepositoryRequest(BaseModel):
    git_url: str = Field(min_length=1)
    name: str | None = None


class FileRecord(BaseModel):
    path: str
    language: str
    size_bytes: int


class ChunkRecord(BaseModel):
    id: str
    path: str
    language: str
    kind: str
    start_line: int
    end_line: int
    line_count: int
    char_count: int


class QueryRequest(BaseModel):
    query: str = Field(min_length=1)
    limit: int = Field(default=5, ge=1, le=20)


class QueryMatch(BaseModel):
    chunk_id: str
    path: str
    language: str
    kind: str
    start_line: int
    end_line: int
    score: float
    preview: str


class QueryResponse(BaseModel):
    repo_id: str
    query: str
    total_matches: int
    matches: list[QueryMatch] = Field(default_factory=list)


class ExplainResponse(BaseModel):
    repo_id: str
    summary: str
    key_points: list[str] = Field(default_factory=list)


class DebugRequest(BaseModel):
    stack_trace: str = Field(min_length=1)
    limit: int = Field(default=5, ge=1, le=20)


class DebugResponse(BaseModel):
    repo_id: str
    diagnostic_query: str
    total_matches: int
    matches: list[QueryMatch] = Field(default_factory=list)


class ArchitectureNode(BaseModel):
    id: str
    label: str
    kind: str


class ArchitectureEdge(BaseModel):
    source: str
    target: str
    relationship: str


class ArchitectureResponse(BaseModel):
    repo_id: str
    summary: str
    diagram: str
    nodes: list[ArchitectureNode] = Field(default_factory=list)
    edges: list[ArchitectureEdge] = Field(default_factory=list)


class SmellRecord(BaseModel):
    id: str
    path: str
    category: str
    severity: str
    line: int | None = None
    detail: str


class SmellResponse(BaseModel):
    repo_id: str
    total_smells: int
    smells: list[SmellRecord] = Field(default_factory=list)


class RefactorSuggestion(BaseModel):
    id: str
    path: str
    title: str
    priority: str
    rationale: str
    suggested_change: str


class RefactorResponse(BaseModel):
    repo_id: str
    summary: str
    suggestions: list[RefactorSuggestion] = Field(default_factory=list)


class TestCandidate(BaseModel):
    id: str
    path: str
    target: str
    test_type: str
    rationale: str
    suggested_cases: list[str] = Field(default_factory=list)


class TestGenerationResponse(BaseModel):
    repo_id: str
    summary: str
    candidates: list[TestCandidate] = Field(default_factory=list)


class RepositoryResponse(BaseModel):
    id: str
    name: str
    source_type: Literal["upload", "git"]
    source_url: str | None = None
    status: str
    root_path: str
    file_count: int
    chunk_count: int = 0
    languages: list[str] = Field(default_factory=list)
    files: list[FileRecord] = Field(default_factory=list)
    chunks: list[ChunkRecord] = Field(default_factory=list)
    created_at: datetime


# ==================== Chat Feature Schemas ====================

class CodeReference(BaseModel):
    file_path: str
    start_line: int
    end_line: int
    language: str
    code_snippet: str | None = None
    reference_type: Literal["direct", "related", "dependency"] = "direct"


class CodeSection(BaseModel):
    file_path: str
    start_line: int
    end_line: int
    language: str
    snippet: str
    explanation: str
    reference_type: Literal["direct", "related", "dependency"] = "direct"


class ChatMessage(BaseModel):
    id: str
    session_id: str
    type: Literal["user", "assistant"]
    content: str
    code_references: list[CodeReference] = Field(default_factory=list)
    metadata: dict = Field(default_factory=dict)
    created_at: datetime


class ChatResponse(BaseModel):
    id: str
    session_id: str
    message_id: str
    response_type: Literal["explanation", "analysis", "summary", "trace"]
    content: str
    code_sections: list[CodeSection] = Field(default_factory=list)
    related_files: list[str] = Field(default_factory=list)
    architecture_notes: str | None = None
    execution_path: list[str] = Field(default_factory=list)
    created_at: datetime


class ChatSession(BaseModel):
    id: str
    repo_id: str
    title: str
    message_count: int = 0
    metadata: dict = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime


class ChatSessionDetail(ChatSession):
    messages: list[ChatMessage] = Field(default_factory=list)


class CreateChatSessionRequest(BaseModel):
    title: str | None = None


class SendMessageRequest(BaseModel):
    content: str = Field(min_length=1, max_length=2000)
    context_mode: Literal["auto", "manual", "minimal"] = "auto"


class SendMessageResponse(BaseModel):
    message: ChatMessage
    response: ChatResponse
    session_updated_at: datetime


class ListChatSessionsResponse(BaseModel):
    repo_id: str
    total_sessions: int
    sessions: list[ChatSession] = Field(default_factory=list)


class AnalyzeStructureResponse(BaseModel):
    repo_id: str
    structure: dict
    modules: list[str] = Field(default_factory=list)
    entry_points: list[str] = Field(default_factory=list)


class AnalyzeFlowResponse(BaseModel):
    repo_id: str
    file_path: str
    functions: list[dict] = Field(default_factory=list)
    call_graph: dict = Field(default_factory=dict)
    control_flow: str | None = None


class DependencyGraphResponse(BaseModel):
    repo_id: str
    nodes: list[dict] = Field(default_factory=list)
    edges: list[dict] = Field(default_factory=list)
    total_dependencies: int = 0
