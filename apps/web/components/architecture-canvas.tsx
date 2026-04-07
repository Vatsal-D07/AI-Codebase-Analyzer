'use client';

import { useEffect, useMemo, useRef, useState } from 'react';

import type { RepositoryRecord } from '../lib/types';

type CanvasNode = {
  id: string;
  title: string;
  kind: string;
  x: number;
  y: number;
  width: number;
  summary: string;
  files: string[];
  details: string[];
  metrics?: string[];
  accent: 'cyan' | 'violet' | 'green' | 'amber';
};

type CanvasEdge = {
  id: string;
  source: string;
  target: string;
  label: string;
};

type NodePosition = {
  x: number;
  y: number;
};

type CanvasLane = {
  id: string;
  title: string;
  subtitle: string;
  x: number;
  y: number;
  width: number;
  height: number;
  accent: CanvasNode['accent'];
};

type Props = {
  repository?: RepositoryRecord | null;
  fullScreen?: boolean;
};

const WORLD_WIDTH = 1560;
const WORLD_HEIGHT = 980;
const NODE_HEIGHT = 180;
const CANVAS_LANES: CanvasLane[] = [
  { id: 'lane-frontend', title: 'Frontend', subtitle: 'UI entry and intake', x: 28, y: 28, width: 336, height: 600, accent: 'cyan' },
  { id: 'lane-workspace', title: 'Workspace', subtitle: 'Tools and live canvas', x: 386, y: 28, width: 356, height: 600, accent: 'violet' },
  { id: 'lane-backend', title: 'Backend', subtitle: 'API and service flow', x: 764, y: 28, width: 688, height: 600, accent: 'green' },
  { id: 'lane-repository', title: 'Repository Data', subtitle: 'Storage and indexed areas', x: 28, y: 652, width: 1424, height: 300, accent: 'amber' },
];

const BASE_NODES: CanvasNode[] = [
  {
    id: 'web-dashboard',
    title: 'Next.js Dashboard',
    kind: 'Frontend Shell',
    x: 60,
    y: 88,
    width: 280,
    summary: 'Primary UI surface for repository intake, architecture exploration, and tool execution.',
    files: ['apps/web/app/page.tsx', 'apps/web/app/layout.tsx'],
    details: ['Client-rendered dashboard', 'Hosts architecture space and analysis panels', 'Reads NEXT_PUBLIC_API_BASE_URL'],
    metrics: ['Route: /', 'Route: /architecture'],
    accent: 'cyan',
  },
  {
    id: 'repo-intake',
    title: 'Repository Intake Form',
    kind: 'Frontend Interaction',
    x: 72,
    y: 348,
    width: 260,
    summary: 'Collects Git URLs and zip uploads, then calls the backend ingestion endpoints.',
    files: ['apps/web/components/repo-intake-form.tsx'],
    details: ['POST /api/repos/connect', 'POST /api/repos/upload', 'Shows ingestion state and errors'],
    metrics: ['Inputs: git, zip'],
    accent: 'cyan',
  },
  {
    id: 'analysis-workspace',
    title: 'Analysis Workspace',
    kind: 'Frontend Tools',
    x: 402,
    y: 86,
    width: 310,
    summary: 'Runs explain, query, debug, architecture, smell, refactor, and test workflows from one dashboard.',
    files: ['apps/web/app/page.tsx'],
    details: ['Explain repository', 'Semantic query and stack trace debugger', 'Architecture, smells, refactors, tests'],
    metrics: ['7 tool panels'],
    accent: 'violet',
  },
  {
    id: 'architecture-ui',
    title: '2D Architecture View',
    kind: 'Frontend Canvas',
    x: 418,
    y: 370,
    width: 294,
    summary: 'Interactive module graph with draggable cards, hover details, and animated relationships.',
    files: ['apps/web/components/architecture-canvas.tsx'],
    details: ['SVG edge layer', 'Draggable nodes', 'Hover detail inspector'],
    metrics: ['World: 1560x980'],
    accent: 'violet',
  },
  {
    id: 'fastapi-app',
    title: 'FastAPI App',
    kind: 'Backend Entry',
    x: 805,
    y: 104,
    width: 260,
    summary: 'Application entrypoint with CORS middleware and router mounting.',
    files: ['apps/api/app/main.py'],
    details: ['FastAPI(title, version)', 'Localhost CORS enabled', 'Includes shared router'],
    metrics: ['Middleware: CORS'],
    accent: 'green',
  },
  {
    id: 'api-router',
    title: 'API Router',
    kind: 'Endpoint Layer',
    x: 1118,
    y: 106,
    width: 300,
    summary: 'Exposes repository ingestion, retrieval, debugging, architecture, smell, refactor, and test endpoints.',
    files: ['apps/api/app/api/routes.py'],
    details: ['GET /health', 'Repository CRUD-style ingestion routes', 'Delegates all business logic to repository_service'],
    metrics: ['9 public endpoints'],
    accent: 'green',
  },
  {
    id: 'schemas-contracts',
    title: 'Pydantic Schemas',
    kind: 'Data Contracts',
    x: 1134,
    y: 382,
    width: 284,
    summary: 'Defines the response and request models shared across ingestion and analysis features.',
    files: ['apps/api/app/schemas.py'],
    details: ['RepositoryResponse', 'Query/Explain/Debug models', 'Architecture/Smell/Refactor/Test models'],
    metrics: ['13 model groups'],
    accent: 'amber',
  },
  {
    id: 'repository-service',
    title: 'Repository Service',
    kind: 'Core Engine',
    x: 790,
    y: 390,
    width: 302,
    summary: 'Single orchestration module handling ingest, scan, chunk, retrieval, architecture synthesis, smells, refactors, and test suggestions.',
    files: ['apps/api/app/services/repository_service.py'],
    details: ['create_from_upload and create_from_git', 'query_repository and debug_stack_trace', 'generate_architecture, smells, refactors, tests'],
    metrics: ['~770 LOC', 'One large service file'],
    accent: 'green',
  },
  {
    id: 'storage-layer',
    title: 'Workspace Storage',
    kind: 'Persistence',
    x: 760,
    y: 684,
    width: 278,
    summary: 'Stores cloned or extracted repositories plus metadata snapshots on the local filesystem.',
    files: ['apps/api/app/core/config.py', 'apps/api/storage/repos/<repo_id>/', '.repo-metadata.json'],
    details: ['APP_STORAGE_ROOT backed', 'Metadata cached as JSON', 'No database or queue yet'],
    metrics: ['Storage: filesystem'],
    accent: 'amber',
  },
  {
    id: 'analysis-engine',
    title: 'Scan + Chunk Engine',
    kind: 'Indexing',
    x: 1080,
    y: 676,
    width: 330,
    summary: 'Scans files, detects languages, builds symbol/window/section chunks, and powers retrieval heuristics.',
    files: ['_scan_files', '_build_chunks', '_symbol_chunks', '_markdown_chunks'],
    details: ['Ignored dirs: .git, node_modules, .next, dist, build', 'Python symbols and markdown sections detected', 'Window fallback for most source files'],
    metrics: ['Chunk types: symbol, section, window'],
    accent: 'amber',
  },
];

const BASE_EDGES: CanvasEdge[] = [
  { id: 'e1', source: 'web-dashboard', target: 'repo-intake', label: 'hosts intake' },
  { id: 'e2', source: 'web-dashboard', target: 'analysis-workspace', label: 'hosts tools' },
  { id: 'e3', source: 'web-dashboard', target: 'architecture-ui', label: 'renders canvas' },
  { id: 'e4', source: 'repo-intake', target: 'api-router', label: 'upload + connect' },
  { id: 'e5', source: 'analysis-workspace', target: 'api-router', label: 'fetch analysis' },
  { id: 'e6', source: 'architecture-ui', target: 'analysis-workspace', label: 'surfaces module map' },
  { id: 'e7', source: 'fastapi-app', target: 'api-router', label: 'includes router' },
  { id: 'e8', source: 'api-router', target: 'schemas-contracts', label: 'serializes with' },
  { id: 'e9', source: 'api-router', target: 'repository-service', label: 'delegates to' },
  { id: 'e10', source: 'repository-service', target: 'storage-layer', label: 'reads + writes' },
  { id: 'e11', source: 'repository-service', target: 'analysis-engine', label: 'indexes through' },
  { id: 'e12', source: 'analysis-engine', target: 'schemas-contracts', label: 'returns models for' },
];

function clamp(value: number, min: number, max: number) {
  return Math.max(min, Math.min(max, value));
}

function topDirectories(repository?: RepositoryRecord | null) {
  if (!repository) {
    return [];
  }

  const counts = new Map<string, number>();
  for (const file of repository.files) {
    const directory = file.path.includes('/') ? file.path.split('/')[0] : 'root';
    counts.set(directory, (counts.get(directory) ?? 0) + 1);
  }

  return [...counts.entries()]
    .sort((left, right) => right[1] - left[1] || left[0].localeCompare(right[0]))
    .slice(0, 4);
}

function topLanguages(repository?: RepositoryRecord | null) {
  if (!repository) {
    return [];
  }

  const counts = new Map<string, number>();
  for (const file of repository.files) {
    counts.set(file.language, (counts.get(file.language) ?? 0) + 1);
  }

  return [...counts.entries()]
    .sort((left, right) => right[1] - left[1] || left[0].localeCompare(right[0]))
    .slice(0, 4);
}

function buildCanvasModel(repository?: RepositoryRecord | null) {
  const directoryNodes: CanvasNode[] = topDirectories(repository).map(([directory, count], index) => ({
    id: `dir-${directory}`,
    title: directory,
    kind: 'Repository Area',
    x: 118 + index * 286,
    y: 748,
    width: 244,
    summary: `Live repository area derived from the loaded file inventory. ${count} indexed files currently map into this top-level zone.`,
    files: repository?.files.filter((file) => (file.path.includes('/') ? file.path.split('/')[0] : 'root') === directory).slice(0, 4).map((file) => file.path) ?? [],
    details: ['Generated from active repository state', 'Useful for module-wise exploration', 'Updates after connect or upload'],
    metrics: [`${count} files`],
    accent: 'cyan',
  }));

  const liveRepositoryNode: CanvasNode | null = repository
    ? {
        id: 'live-repository',
        title: repository.name,
        kind: 'Active Repository',
        x: 1182,
        y: 676,
        width: 260,
        summary: 'Live node representing the currently loaded repository and its indexed structure.',
        files: repository.files.slice(0, 5).map((file) => file.path),
        details: [
          `${repository.file_count} files indexed`,
          `${repository.chunk_count} chunks prepared`,
          `Source type: ${repository.source_type}`,
        ],
        metrics: topLanguages(repository).map(([language, count]) => `${language}: ${count}`),
        accent: 'violet',
      }
    : null;

  const nodes = [...BASE_NODES, ...(liveRepositoryNode ? [liveRepositoryNode] : []), ...directoryNodes];
  const edges = [...BASE_EDGES];

  if (liveRepositoryNode) {
    edges.push({ id: 'live-1', source: 'storage-layer', target: 'live-repository', label: 'contains repo root' });
    edges.push({ id: 'live-2', source: 'analysis-engine', target: 'live-repository', label: 'indexes loaded files' });
    for (const node of directoryNodes) {
      edges.push({ id: `dir-edge-${node.id}`, source: 'live-repository', target: node.id, label: 'top-level area' });
    }
  }

  return { nodes, edges };
}

function accentClass(accent: CanvasNode['accent']) {
  return `accent-${accent}`;
}

function edgePath(startX: number, startY: number, endX: number, endY: number) {
  const midX = startX + (endX - startX) / 2;
  return `M ${startX} ${startY} L ${midX} ${startY} L ${midX} ${endY} L ${endX} ${endY}`;
}

export function ArchitectureCanvas({ repository = null, fullScreen = false }: Props) {
  const { nodes, edges } = useMemo(() => buildCanvasModel(repository), [repository]);
  const nodeMap = useMemo(() => new Map(nodes.map((node) => [node.id, node])), [nodes]);
  const [positions, setPositions] = useState<Record<string, NodePosition>>(() => Object.fromEntries(nodes.map((node) => [node.id, { x: node.x, y: node.y }])));
  const [activeNodeId, setActiveNodeId] = useState(nodes[0]?.id ?? '');
  const [hoveredNodeId, setHoveredNodeId] = useState<string | null>(null);
  const worldRef = useRef<HTMLDivElement | null>(null);
  const dragState = useRef<{ nodeId: string; offsetX: number; offsetY: number } | null>(null);
  const pendingPosition = useRef<{ nodeId: string; x: number; y: number } | null>(null);
  const frameRef = useRef<number | null>(null);

  useEffect(() => {
    setPositions((current) => {
      const next: Record<string, NodePosition> = {};
      for (const node of nodes) {
        next[node.id] = current[node.id] ?? { x: node.x, y: node.y };
      }
      return next;
    });

    setActiveNodeId((current) => (nodeMap.has(current) ? current : nodes[0]?.id ?? ''));
  }, [nodeMap, nodes]);

  useEffect(() => {
    function handlePointerMove(event: PointerEvent) {
      if (!dragState.current || !worldRef.current) {
        return;
      }

      const node = nodeMap.get(dragState.current.nodeId);
      if (!node) {
        return;
      }

      const worldRect = worldRef.current.getBoundingClientRect();
      const localX = event.clientX - worldRect.left + worldRef.current.scrollLeft;
      const localY = event.clientY - worldRect.top + worldRef.current.scrollTop;

      const x = clamp(localX - dragState.current.offsetX, 12, WORLD_WIDTH - node.width - 12);
      const y = clamp(localY - dragState.current.offsetY, 12, WORLD_HEIGHT - NODE_HEIGHT - 12);

      pendingPosition.current = { nodeId: node.id, x, y };
      if (frameRef.current !== null) {
        return;
      }

      frameRef.current = window.requestAnimationFrame(() => {
        frameRef.current = null;
        const next = pendingPosition.current;
        if (!next) {
          return;
        }

        setPositions((current) => ({
          ...current,
          [next.nodeId]: { x: next.x, y: next.y },
        }));
      });
    }

    function handlePointerUp() {
      dragState.current = null;
      pendingPosition.current = null;
    }

    window.addEventListener('pointermove', handlePointerMove);
    window.addEventListener('pointerup', handlePointerUp);

    return () => {
      window.removeEventListener('pointermove', handlePointerMove);
      window.removeEventListener('pointerup', handlePointerUp);
      if (frameRef.current !== null) {
        window.cancelAnimationFrame(frameRef.current);
      }
    };
  }, [nodeMap]);

  const selectedNode = nodeMap.get(hoveredNodeId ?? activeNodeId) ?? nodes[0] ?? null;
  const activeConnectionIds = new Set(
    selectedNode ? edges.filter((edge) => edge.source === selectedNode.id || edge.target === selectedNode.id).map((edge) => edge.id) : []
  );

  function resetLayout() {
    setPositions(Object.fromEntries(nodes.map((node) => [node.id, { x: node.x, y: node.y }])));
    dragState.current = null;
    pendingPosition.current = null;
  }

  return (
    <section className={`section architecture-section ${fullScreen ? 'architecture-section-fullscreen' : ''}`} id="architecture-canvas">
      <div className={`card architecture-canvas stack ${fullScreen ? 'architecture-canvas-fullscreen' : ''}`}>
        <div className="architecture-header-row">
          <div className="architecture-heading stack-tight">
            <span className="eyebrow">Interactive 2D System Map</span>
            <h2>Module-wise architecture workspace</h2>
            <p className="muted architecture-copy">
              Drag nodes across the 2D plane, hover any module for implementation details, and inspect the real frontend,
              API, service, schema, storage, and live repository areas in one connected architecture surface.
            </p>
          </div>

          <div className="canvas-summary-strip">
            <div className="canvas-stat accent-cyan">
              <span>Modules</span>
              <strong>{nodes.length}</strong>
            </div>
            <div className="canvas-stat accent-violet">
              <span>Connections</span>
              <strong>{edges.length}</strong>
            </div>
            <div className="canvas-stat accent-green">
              <span>Canvas Mode</span>
              <strong>Drag + Hover</strong>
            </div>
            <div className="canvas-stat accent-amber">
              <span>Live Repo</span>
              <strong>{repository ? 'Attached' : 'Not loaded'}</strong>
            </div>
          </div>
        </div>

        <div className="architecture-workspace-grid">
          <div className="canvas-shell">
             <div className="canvas-toolbar">
               <div className="canvas-legend">
                 <span className="legend-pill accent-cyan">Frontend</span>
                 <span className="legend-pill accent-violet">Workspace</span>
                 <span className="legend-pill accent-green">Backend</span>
                 <span className="legend-pill accent-amber">Storage + Data</span>
               </div>
               <div className="canvas-toolbar-actions">
                 <div className="canvas-hint muted">Select a module to focus its flow, drag cards to adjust, reset to clean the layout.</div>
                 <button className="button secondary canvas-reset-button" onClick={resetLayout} type="button">
                   Reset Layout
                 </button>
               </div>
             </div>

             <div className={`canvas-world ${fullScreen ? 'canvas-world-fullscreen' : ''}`} ref={worldRef} style={{ height: fullScreen ? 'calc(100vh - 280px)' : `${WORLD_HEIGHT}px` }}>
               <svg className="canvas-edges" viewBox={`0 0 ${WORLD_WIDTH} ${WORLD_HEIGHT}`} aria-hidden="true">
                 <defs>
                   <linearGradient id="edge-gradient" x1="0%" x2="100%" y1="0%" y2="100%">
                     <stop offset="0%" stopColor="rgba(125, 211, 252, 0.85)" />
                     <stop offset="100%" stopColor="rgba(139, 92, 246, 0.45)" />
                   </linearGradient>
                   <marker id="edge-arrow" markerWidth="10" markerHeight="10" refX="8" refY="5" markerUnits="strokeWidth" orient="auto">
                     <path d="M 0 0 L 10 5 L 0 10 z" fill="rgba(191, 219, 254, 0.72)" />
                   </marker>
                 </defs>
                 {CANVAS_LANES.map((lane) => (
                   <g className={`canvas-lane-guide ${accentClass(lane.accent)}`} key={lane.id}>
                     <rect className="canvas-lane-panel" height={lane.height} rx="26" ry="26" width={lane.width} x={lane.x} y={lane.y} />
                     <text className="canvas-lane-title" x={lane.x + 22} y={lane.y + 34}>
                       {lane.title}
                     </text>
                     <text className="canvas-lane-subtitle" x={lane.x + 22} y={lane.y + 58}>
                       {lane.subtitle}
                     </text>
                   </g>
                 ))}
                 {edges.map((edge) => {
                   const sourceNode = nodeMap.get(edge.source);
                   const targetNode = nodeMap.get(edge.target);
                   const sourcePosition = sourceNode ? positions[sourceNode.id] : null;
                   const targetPosition = targetNode ? positions[targetNode.id] : null;
                  if (!sourceNode || !targetNode || !sourcePosition || !targetPosition) {
                    return null;
                  }

                   const startX = sourcePosition.x + sourceNode.width;
                   const startY = sourcePosition.y + NODE_HEIGHT / 2;
                   const endX = targetPosition.x;
                   const endY = targetPosition.y + NODE_HEIGHT / 2;
                   const midX = (startX + endX) / 2;
                   const midY = (startY + endY) / 2;
                   const isActiveConnection = activeConnectionIds.has(edge.id);

                   return (
                     <g className={`canvas-edge-group ${isActiveConnection ? 'is-active' : 'is-muted'}`} key={edge.id}>
                       <path
                         className="canvas-edge-line"
                         d={edgePath(startX, startY, endX, endY)}
                         markerEnd="url(#edge-arrow)"
                       />
                       {isActiveConnection ? (
                         <text className="canvas-edge-label" x={midX} y={midY - 10}>
                           {edge.label}
                         </text>
                       ) : null}
                     </g>
                   );
                 })}
               </svg>

              {nodes.map((node) => {
                const position = positions[node.id] ?? { x: node.x, y: node.y };
                const isActive = selectedNode?.id === node.id;

                return (
                  <button
                    className={`canvas-node-card ${accentClass(node.accent)} ${isActive ? 'is-active' : ''}`}
                    key={node.id}
                    aria-pressed={activeNodeId === node.id}
                    aria-label={`${node.title}, ${node.kind}`}
                    onClick={() => setActiveNodeId(node.id)}
                    onMouseEnter={() => setHoveredNodeId(node.id)}
                    onMouseLeave={() => setHoveredNodeId((current) => (current === node.id ? null : current))}
                    onPointerDown={(event) => {
                      event.currentTarget.setPointerCapture(event.pointerId);
                      const worldRect = worldRef.current?.getBoundingClientRect();
                      const localX = worldRect && worldRef.current ? event.clientX - worldRect.left + worldRef.current.scrollLeft : position.x;
                      const localY = worldRect && worldRef.current ? event.clientY - worldRect.top + worldRef.current.scrollTop : position.y;
                      dragState.current = {
                        nodeId: node.id,
                        offsetX: localX - position.x,
                        offsetY: localY - position.y,
                      };
                      setActiveNodeId(node.id);
                    }}
                    style={{ transform: `translate3d(${position.x}px, ${position.y}px, 0)`, width: `${node.width}px`, height: `${NODE_HEIGHT}px` }}
                    type="button"
                  >
                    <span className="canvas-node-kind-label">{node.kind}</span>
                    <strong>{node.title}</strong>
                    <p>{node.summary}</p>
                    <div className="canvas-node-files">
                      {node.files.slice(0, 2).map((file) => (
                        <span key={file}>{file}</span>
                      ))}
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          <aside className="canvas-inspector">
            {selectedNode ? (
              <div className={`inspector-card ${accentClass(selectedNode.accent)}`}>
                <div className="inspector-header">
                  <span className="eyebrow">{selectedNode.kind}</span>
                  <h3>{selectedNode.title}</h3>
                  <p className="muted">{selectedNode.summary}</p>
                </div>

                {selectedNode.metrics?.length ? (
                  <div className="inspector-metrics">
                    {selectedNode.metrics.map((metric) => (
                      <span key={metric}>{metric}</span>
                    ))}
                  </div>
                ) : null}

                <div className="inspector-section">
                  <h4>Implementation details</h4>
                  <ul className="detail-list compact-list">
                    {selectedNode.details.map((detail) => (
                      <li key={detail}>{detail}</li>
                    ))}
                  </ul>
                </div>

                <div className="inspector-section">
                  <h4>Files and symbols</h4>
                  <ul className="detail-list compact-list">
                    {selectedNode.files.map((file) => (
                      <li key={file}>{file}</li>
                    ))}
                  </ul>
                </div>
              </div>
            ) : null}

            <div className="inspector-card inspector-notes">
              <h3>How to use this canvas</h3>
              <ul className="detail-list compact-list">
                <li>Drag any module card to reshape the architecture plane.</li>
                <li>Hover to preview full implementation context in the inspector.</li>
                <li>Click a node to pin its details while you continue exploring.</li>
                <li>Load a repository to add live top-level module areas to the graph.</li>
              </ul>
            </div>
          </aside>
        </div>
      </div>
    </section>
  );
}
