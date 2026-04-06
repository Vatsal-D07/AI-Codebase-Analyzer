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
