export type FileRecord = {
  path: string;
  language: string;
  size_bytes: number;
};

export type ChunkRecord = {
  id: string;
  path: string;
  language: string;
  kind: string;
  start_line: number;
  end_line: number;
  line_count: number;
  char_count: number;
};

export type RepositoryRecord = {
  id: string;
  name: string;
  source_type: "upload" | "git";
  source_url?: string | null;
  status: string;
  root_path: string;
  file_count: number;
  chunk_count: number;
  languages: string[];
  files: FileRecord[];
  chunks: ChunkRecord[];
  created_at: string;
};

export type QueryMatch = {
  chunk_id: string;
  path: string;
  language: string;
  kind: string;
  start_line: number;
  end_line: number;
  score: number;
  preview: string;
};

export type QueryResponse = {
  repo_id: string;
  query: string;
  total_matches: number;
  matches: QueryMatch[];
};

export type ExplainResponse = {
  repo_id: string;
  summary: string;
  key_points: string[];
};

export type DebugResponse = {
  repo_id: string;
  diagnostic_query: string;
  total_matches: number;
  matches: QueryMatch[];
};

export type ArchitectureNode = {
  id: string;
  label: string;
  kind: string;
};

export type ArchitectureEdge = {
  source: string;
  target: string;
  relationship: string;
};

export type ArchitectureResponse = {
  repo_id: string;
  summary: string;
  diagram: string;
  nodes: ArchitectureNode[];
  edges: ArchitectureEdge[];
};

export type SmellRecord = {
  id: string;
  path: string;
  category: string;
  severity: string;
  line?: number | null;
  detail: string;
};

export type SmellResponse = {
  repo_id: string;
  total_smells: number;
  smells: SmellRecord[];
};

export type RefactorSuggestion = {
  id: string;
  path: string;
  title: string;
  priority: string;
  rationale: string;
  suggested_change: string;
};

export type RefactorResponse = {
  repo_id: string;
  summary: string;
  suggestions: RefactorSuggestion[];
};

export type TestCandidate = {
  id: string;
  path: string;
  target: string;
  test_type: string;
  rationale: string;
  suggested_cases: string[];
};

export type TestGenerationResponse = {
  repo_id: string;
  summary: string;
  candidates: TestCandidate[];
};

// ==================== Chat Feature Types ====================

export type CodeReference = {
  file_path: string;
  start_line: number;
  end_line: number;
  language: string;
  code_snippet?: string | null;
  reference_type: "direct" | "related" | "dependency";
};

export type CodeSection = {
  file_path: string;
  start_line: number;
  end_line: number;
  language: string;
  snippet: string;
  explanation: string;
  reference_type: "direct" | "related" | "dependency";
};

export type ChatMessage = {
  id: string;
  session_id: string;
  type: "user" | "assistant";
  content: string;
  code_references: CodeReference[];
  metadata: Record<string, any>;
  created_at: string;
};

export type ChatResponse = {
  id: string;
  session_id: string;
  message_id: string;
  response_type: "explanation" | "analysis" | "summary" | "trace";
  content: string;
  code_sections: CodeSection[];
  related_files: string[];
  architecture_notes?: string | null;
  execution_path: string[];
  created_at: string;
};

export type ChatSession = {
  id: string;
  repo_id: string;
  title: string;
  message_count: number;
  metadata: Record<string, any>;
  created_at: string;
  updated_at: string;
};

export type ChatSessionDetail = ChatSession & {
  messages: ChatMessage[];
};

export type CreateChatSessionRequest = {
  title?: string | null;
};

export type SendMessageRequest = {
  content: string;
  context_mode: "auto" | "manual" | "minimal";
};

export type SendMessageResponse = {
  message: ChatMessage;
  response: ChatResponse;
  session_updated_at: string;
};

export type ListChatSessionsResponse = {
  repo_id: string;
  total_sessions: number;
  sessions: ChatSession[];
};

export type AnalyzeStructureResponse = {
  repo_id: string;
  structure: Record<string, any>;
  modules: string[];
  entry_points: string[];
};

export type AnalyzeFlowResponse = {
  repo_id: string;
  file_path: string;
  functions: Array<Record<string, any>>;
  call_graph: Record<string, any>;
  control_flow?: string | null;
};

export type DependencyGraphResponse = {
  repo_id: string;
  nodes: Array<Record<string, any>>;
  edges: Array<Record<string, any>>;
  total_dependencies: number;
};
