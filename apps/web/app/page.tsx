'use client';

import Link from 'next/link';
import { FormEvent, useState } from 'react';

import { ArchitectureCanvas } from '../components/architecture-canvas';
import { RepoIntakeForm } from '../components/repo-intake-form';
import type { ArchitectureResponse, DebugResponse, ExplainResponse, QueryResponse, RefactorResponse, RepositoryRecord, SmellResponse, TestGenerationResponse } from '../lib/types';


const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? 'http://localhost:8000';


const FEATURE_PILLS = [
  'Codebase Explainer',
  'Semantic Search',
  'Stack Trace Debugger',
  'Architecture Diagram Generator',
  'Code Smell Detector',
  'Test Generator',
  'Refactor Suggestions',
  'Git Time Machine',
];


export default function HomePage() {
  const [repository, setRepository] = useState<RepositoryRecord | null>(null);
  const [query, setQuery] = useState('');
  const [queryResults, setQueryResults] = useState<QueryResponse | null>(null);
  const [queryLoading, setQueryLoading] = useState(false);
  const [queryError, setQueryError] = useState('');
  const [explanation, setExplanation] = useState<ExplainResponse | null>(null);
  const [explainLoading, setExplainLoading] = useState(false);
  const [explainError, setExplainError] = useState('');
  const [stackTrace, setStackTrace] = useState('');
  const [debugResults, setDebugResults] = useState<DebugResponse | null>(null);
  const [debugLoading, setDebugLoading] = useState(false);
  const [debugError, setDebugError] = useState('');
  const [architecture, setArchitecture] = useState<ArchitectureResponse | null>(null);
  const [architectureLoading, setArchitectureLoading] = useState(false);
  const [architectureError, setArchitectureError] = useState('');
  const [smellResults, setSmellResults] = useState<SmellResponse | null>(null);
  const [smellLoading, setSmellLoading] = useState(false);
  const [smellError, setSmellError] = useState('');
  const [refactorResults, setRefactorResults] = useState<RefactorResponse | null>(null);
  const [refactorLoading, setRefactorLoading] = useState(false);
  const [refactorError, setRefactorError] = useState('');
  const [testResults, setTestResults] = useState<TestGenerationResponse | null>(null);
  const [testLoading, setTestLoading] = useState(false);
  const [testError, setTestError] = useState('');

  async function handleExplainClick() {
    if (!repository) {
      return;
    }

    setExplainLoading(true);
    setExplainError('');

    try {
      const response = await fetch(`${API_BASE_URL}/api/repos/${repository.id}/explain`);
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail ?? 'Unable to explain repository');
      }

      setExplanation(data as ExplainResponse);
    } catch (error) {
      setExplainError(error instanceof Error ? error.message : 'Unexpected error');
      setExplanation(null);
    } finally {
      setExplainLoading(false);
    }
  }

  async function handleQuerySubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!repository || !query.trim()) {
      return;
    }

    setQueryLoading(true);
    setQueryError('');

    try {
      const response = await fetch(`${API_BASE_URL}/api/repos/${repository.id}/query`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query,
          limit: 6,
        }),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail ?? 'Unable to query repository');
      }

      setQueryResults(data as QueryResponse);
    } catch (error) {
      setQueryError(error instanceof Error ? error.message : 'Unexpected error');
      setQueryResults(null);
    } finally {
      setQueryLoading(false);
    }
  }

  async function handleArchitectureClick() {
    if (!repository) {
      return;
    }

    setArchitectureLoading(true);
    setArchitectureError('');

    try {
      const response = await fetch(`${API_BASE_URL}/api/repos/${repository.id}/architecture`);
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail ?? 'Unable to generate architecture view');
      }

      setArchitecture(data as ArchitectureResponse);
    } catch (error) {
      setArchitectureError(error instanceof Error ? error.message : 'Unexpected error');
      setArchitecture(null);
    } finally {
      setArchitectureLoading(false);
    }
  }

  async function handleSmellScanClick() {
    if (!repository) {
      return;
    }

    setSmellLoading(true);
    setSmellError('');

    try {
      const response = await fetch(`${API_BASE_URL}/api/repos/${repository.id}/smells`);
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail ?? 'Unable to scan code smells');
      }

      setSmellResults(data as SmellResponse);
    } catch (error) {
      setSmellError(error instanceof Error ? error.message : 'Unexpected error');
      setSmellResults(null);
    } finally {
      setSmellLoading(false);
    }
  }

  async function handleRefactorClick() {
    if (!repository) {
      return;
    }

    setRefactorLoading(true);
    setRefactorError('');

    try {
      const response = await fetch(`${API_BASE_URL}/api/repos/${repository.id}/refactors`);
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail ?? 'Unable to generate refactor suggestions');
      }

      setRefactorResults(data as RefactorResponse);
    } catch (error) {
      setRefactorError(error instanceof Error ? error.message : 'Unexpected error');
      setRefactorResults(null);
    } finally {
      setRefactorLoading(false);
    }
  }

  async function handleTestClick() {
    if (!repository) {
      return;
    }

    setTestLoading(true);
    setTestError('');

    try {
      const response = await fetch(`${API_BASE_URL}/api/repos/${repository.id}/tests`);
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail ?? 'Unable to generate test targets');
      }

      setTestResults(data as TestGenerationResponse);
    } catch (error) {
      setTestError(error instanceof Error ? error.message : 'Unexpected error');
      setTestResults(null);
    } finally {
      setTestLoading(false);
    }
  }

  async function handleDebugSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!repository || !stackTrace.trim()) {
      return;
    }

    setDebugLoading(true);
    setDebugError('');

    try {
      const response = await fetch(`${API_BASE_URL}/api/repos/${repository.id}/debug`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          stack_trace: stackTrace,
          limit: 6,
        }),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail ?? 'Unable to debug stack trace');
      }

      setDebugResults(data as DebugResponse);
    } catch (error) {
      setDebugError(error instanceof Error ? error.message : 'Unexpected error');
      setDebugResults(null);
    } finally {
      setDebugLoading(false);
    }
  }

  const dashboardStats = [
    {
      label: 'Repository status',
      value: repository?.status ?? 'Waiting',
      detail: repository ? repository.name : 'Connect a repo to activate the workspace',
    },
    {
      label: 'Indexed files',
      value: repository ? String(repository.file_count) : '--',
      detail: repository ? 'Parsed into file inventory' : 'No repository loaded yet',
    },
    {
      label: 'Prepared chunks',
      value: repository ? String(repository.chunk_count) : '--',
      detail: repository ? 'Ready for retrieval workflows' : 'Generated after ingestion',
    },
    {
      label: 'Languages',
      value: repository?.languages.length ? String(repository.languages.length) : '--',
      detail: repository?.languages.join(', ') || 'Detected after indexing',
    },
  ];

  return (
    <main className="page-shell">
      <section className="dashboard-topbar">
        <div>
          <span className="eyebrow">AI Codebase Assistant</span>
          <h1 className="dashboard-title">Repository intelligence dashboard</h1>
        </div>
        <div className="topbar-actions">
          {repository && (
            <Link className="button hero-link" href={`/chat?repo_id=${repository.id}`}>
              Chat with Code
            </Link>
          )}
          <Link className="button hero-link" href="/architecture">
            Open Full Canvas
          </Link>
          <a className="button secondary hero-link" href="#workspace-panels">
            Explore Workspace
          </a>
        </div>
      </section>

      <section className="hero dashboard-hero">
        <div className="card hero-copy hero-panel stack">
          <div className="hero-copy-block">
            <span className="eyebrow">Live System View</span>
            <h2>See the architecture first, then drill into the codebase.</h2>
            <p>
              The canvas is now a primary dashboard panel instead of a buried section. Connect a repository, inspect the
              current platform shape, and run explain, search, debugging, refactor, smell, and test workflows from one place.
            </p>
          </div>

          <div className="hero-actions">
            <a className="button hero-link" href="#architecture-canvas">
              View Live Canvas
            </a>
            <Link className="button secondary hero-link" href="/architecture">
              Open Dedicated Canvas Page
            </Link>
          </div>

          <div className="feature-grid">
            {FEATURE_PILLS.map((feature) => (
              <div className="feature-pill" key={feature}>
                {feature}
              </div>
            ))}
          </div>
        </div>

        <div className="dashboard-side stack">
          <div className="card dashboard-metrics">
            <div className="section-heading">
              <span className="eyebrow">Workspace Pulse</span>
              <h2>Current ingestion state</h2>
            </div>
            <div className="metric-grid">
              {dashboardStats.map((stat) => (
                <div className="metric-card" key={stat.label}>
                  <span>{stat.label}</span>
                  <strong>{stat.value}</strong>
                  <p>{stat.detail}</p>
                </div>
              ))}
            </div>
          </div>

          <RepoIntakeForm onRepositoryReady={setRepository} />
        </div>
      </section>

      <ArchitectureCanvas repository={repository} />

      <section className="section" id="workspace-panels">
        <div className="section-heading">
          <span className="eyebrow">Analysis Workspace</span>
          <h2>Repository snapshot and tool outputs</h2>
        </div>
        {repository ? (
          <div className="workspace-grid">
            <div className="card repo-summary stack">
              <div className="repo-summary-header">
                <div>
                  <span className="eyebrow">Loaded Repository</span>
                  <h3>{repository.name}</h3>
                  <p className="muted">
                    Source: {repository.source_type}
                    {repository.source_url ? ` • ${repository.source_url}` : ''}
                  </p>
                </div>
              </div>

              <div className="repo-meta">
                <div>
                  <strong>{repository.file_count}</strong>
                  <div className="muted">indexed files</div>
                </div>
                <div>
                  <strong>{repository.languages.join(', ') || 'unknown'}</strong>
                  <div className="muted">detected languages</div>
                </div>
                <div>
                  <strong>{repository.status}</strong>
                  <div className="muted">processing status</div>
                </div>
                <div>
                  <strong>{repository.chunk_count}</strong>
                  <div className="muted">prepared chunks</div>
                </div>
              </div>

              <div className="tool-grid">
                <section className="tool-panel">
                  <h2>Architecture Diagram Generator</h2>
                  <button className="button" disabled={architectureLoading} onClick={handleArchitectureClick} type="button">
                    {architectureLoading ? 'Generating...' : 'Generate Architecture View'}
                  </button>
                  {architectureError ? <div className="status-error section-tight">{architectureError}</div> : null}
                  {architecture ? (
                    <div className="card inset-card section-tight stack">
                      <p className="preview summary-copy">{architecture.summary}</p>
                      <pre className="diagram-block">{architecture.diagram}</pre>
                    </div>
                  ) : null}
                </section>

                <section className="tool-panel">
                  <h2>Codebase Explainer</h2>
                  <button className="button" disabled={explainLoading} onClick={handleExplainClick} type="button">
                    {explainLoading ? 'Explaining...' : 'Generate Repository Summary'}
                  </button>
                  {explainError ? <div className="status-error section-tight">{explainError}</div> : null}
                  {explanation ? (
                    <div className="card inset-card section-tight">
                      <p className="preview summary-copy">{explanation.summary}</p>
                      <ul className="detail-list">
                        {explanation.key_points.map((point) => (
                          <li key={point}>{point}</li>
                        ))}
                      </ul>
                    </div>
                  ) : null}
                </section>

                <section className="tool-panel">
                  <h2>Code Smell Detector</h2>
                  <button className="button secondary" disabled={smellLoading} onClick={handleSmellScanClick} type="button">
                    {smellLoading ? 'Scanning...' : 'Scan for Code Smells'}
                  </button>
                  {smellError ? <div className="status-error section-tight">{smellError}</div> : null}
                  {smellResults ? (
                    <ul className="file-list section-tight">
                      {smellResults.smells.length ? (
                        smellResults.smells.map((smell) => (
                          <li key={smell.id}>
                            <strong>
                              {smell.path}
                              {smell.line ? `:${smell.line}` : ''}
                            </strong>
                            <div className="muted">
                              {smell.severity} • {smell.category}
                            </div>
                            <p className="preview">{smell.detail}</p>
                          </li>
                        ))
                      ) : (
                        <li>
                          <strong>No smells found</strong>
                          <div className="muted">The current heuristics did not flag any obvious issues.</div>
                        </li>
                      )}
                    </ul>
                  ) : null}
                </section>

                <section className="tool-panel">
                  <h2>Refactor Suggestions</h2>
                  <button className="button" disabled={refactorLoading} onClick={handleRefactorClick} type="button">
                    {refactorLoading ? 'Analyzing...' : 'Generate Refactor Suggestions'}
                  </button>
                  {refactorError ? <div className="status-error section-tight">{refactorError}</div> : null}
                  {refactorResults ? (
                    <div className="section-tight stack">
                      <p className="preview summary-copy">{refactorResults.summary}</p>
                      <ul className="file-list">
                        {refactorResults.suggestions.length ? (
                          refactorResults.suggestions.map((suggestion) => (
                            <li key={suggestion.id}>
                              <strong>{suggestion.title}</strong>
                              <div className="muted">
                                {suggestion.priority} priority • {suggestion.path}
                              </div>
                              <p className="preview">{suggestion.rationale}</p>
                              <p className="preview"><strong>Suggested change:</strong> {suggestion.suggested_change}</p>
                            </li>
                          ))
                        ) : (
                          <li>
                            <strong>No suggestions generated</strong>
                            <div className="muted">The current heuristics did not find obvious refactor hotspots.</div>
                          </li>
                        )}
                      </ul>
                    </div>
                  ) : null}
                </section>

                <section className="tool-panel">
                  <h2>Test Generator</h2>
                  <button className="button secondary" disabled={testLoading} onClick={handleTestClick} type="button">
                    {testLoading ? 'Generating...' : 'Generate Test Targets'}
                  </button>
                  {testError ? <div className="status-error section-tight">{testError}</div> : null}
                  {testResults ? (
                    <div className="section-tight stack">
                      <p className="preview summary-copy">{testResults.summary}</p>
                      <ul className="file-list">
                        {testResults.candidates.length ? (
                          testResults.candidates.map((candidate) => (
                            <li key={candidate.id}>
                              <strong>{candidate.path}</strong>
                              <div className="muted">
                                {candidate.test_type} test • target {candidate.target}
                              </div>
                              <p className="preview">{candidate.rationale}</p>
                              <ul className="detail-list">
                                {candidate.suggested_cases.map((testCase) => (
                                  <li key={testCase}>{testCase}</li>
                                ))}
                              </ul>
                            </li>
                          ))
                        ) : (
                          <li>
                            <strong>No test targets generated</strong>
                            <div className="muted">This scaffold currently suggests tests for Python symbols only.</div>
                          </li>
                        )}
                      </ul>
                    </div>
                  ) : null}
                </section>

                <section className="tool-panel tool-panel-wide">
                  <h2>Repository Query</h2>
                  <form className="stack" onSubmit={handleQuerySubmit}>
                    <input
                      className="input"
                      onChange={(event) => setQuery(event.target.value)}
                      placeholder="Ask about auth flow, routes, file parsing, symbols..."
                      value={query}
                    />
                    <button className="button" disabled={queryLoading || !query.trim()} type="submit">
                      {queryLoading ? 'Searching...' : 'Search Repository Chunks'}
                    </button>
                  </form>
                  {queryError ? <div className="status-error section-tight">{queryError}</div> : null}
                  {queryResults ? (
                    <ul className="file-list section-tight">
                      {queryResults.matches.length ? (
                        queryResults.matches.map((match) => (
                          <li key={match.chunk_id}>
                            <strong>
                              {match.path} ({match.start_line}-{match.end_line})
                            </strong>
                            <div className="muted">
                              {match.kind} • {match.language} • score {match.score}
                            </div>
                            <p className="preview">{match.preview}</p>
                          </li>
                        ))
                      ) : (
                        <li>
                          <strong>No matches found</strong>
                          <div className="muted">Try narrower terms from file names, symbols, or docs headings.</div>
                        </li>
                      )}
                    </ul>
                  ) : null}
                </section>

                <section className="tool-panel tool-panel-wide">
                  <h2>Stack Trace Debugger</h2>
                  <form className="stack" onSubmit={handleDebugSubmit}>
                    <textarea
                      className="input textarea"
                      onChange={(event) => setStackTrace(event.target.value)}
                      placeholder="Paste a Python, Node, or browser stack trace here..."
                      value={stackTrace}
                    />
                    <button className="button secondary" disabled={debugLoading || !stackTrace.trim()} type="submit">
                      {debugLoading ? 'Debugging...' : 'Find Relevant Chunks'}
                    </button>
                  </form>
                  {debugError ? <div className="status-error section-tight">{debugError}</div> : null}
                  {debugResults ? (
                    <div className="section-tight">
                      <div className="muted">Diagnostic query: {debugResults.diagnostic_query}</div>
                      <ul className="file-list section-tight">
                        {debugResults.matches.length ? (
                          debugResults.matches.map((match) => (
                            <li key={match.chunk_id}>
                              <strong>
                                {match.path} ({match.start_line}-{match.end_line})
                              </strong>
                              <div className="muted">
                                {match.kind} • {match.language} • score {match.score}
                              </div>
                              <p className="preview">{match.preview}</p>
                            </li>
                          ))
                        ) : (
                          <li>
                            <strong>No likely matches found</strong>
                            <div className="muted">Try including more of the exception message or the failing file path.</div>
                          </li>
                        )}
                      </ul>
                    </div>
                  ) : null}
                </section>
              </div>

              <div className="inventory-grid">
                <section className="tool-panel">
                  <h2>File Inventory</h2>
                  <ul className="file-list">
                    {repository.files.slice(0, 12).map((file) => (
                      <li key={file.path}>
                        <strong>{file.path}</strong>
                        <div className="muted">
                          {file.language} • {file.size_bytes} bytes
                        </div>
                      </li>
                    ))}
                  </ul>
                </section>

                <section className="tool-panel">
                  <h2>Chunk Preview</h2>
                  <ul className="file-list">
                    {repository.chunks.slice(0, 12).map((chunk) => (
                      <li key={chunk.id}>
                        <strong>{chunk.path}</strong>
                        <div className="muted">
                          {chunk.kind} • lines {chunk.start_line}-{chunk.end_line} • {chunk.language}
                        </div>
                      </li>
                    ))}
                  </ul>
                </section>
              </div>
            </div>
          </div>
        ) : (
          <div className="card repo-summary empty-state">
            <span className="eyebrow">No Active Repository</span>
            <h3>Connect a repository to light up the workspace.</h3>
            <p className="muted">
              Once a repository is loaded, this dashboard will show the file inventory, chunk preview, architecture diagram,
              explain output, search results, debugger matches, smell findings, refactor opportunities, and suggested tests.
            </p>
          </div>
        )}
      </section>
    </main>
  );
}
