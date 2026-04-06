from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import subprocess
import uuid
import zipfile

from fastapi import HTTPException, UploadFile

from app.core.config import settings
from app.schemas import ArchitectureEdge, ArchitectureNode, ArchitectureResponse, DebugResponse, ChunkRecord, ExplainResponse, FileRecord, QueryMatch, QueryResponse, RefactorResponse, RefactorSuggestion, RepositoryResponse, SmellRecord, SmellResponse, TestCandidate, TestGenerationResponse


IGNORED_DIRS = {
    ".git",
    "node_modules",
    ".next",
    "dist",
    "build",
    "coverage",
    "__pycache__",
    ".venv",
}

LANGUAGE_MAP = {
    ".py": "python",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".js": "javascript",
    ".jsx": "javascript",
    ".java": "java",
    ".go": "go",
    ".rs": "rust",
    ".md": "markdown",
    ".json": "json",
    ".yml": "yaml",
    ".yaml": "yaml",
    ".toml": "toml",
    ".css": "css",
    ".html": "html",
}

WINDOW_CHUNK_LANGUAGES = {
    "python",
    "typescript",
    "javascript",
    "java",
    "go",
    "rust",
    "markdown",
    "json",
    "yaml",
    "toml",
    "css",
    "html",
    "text",
}

PYTHON_SYMBOL_PATTERN = re.compile(r"^\s*(?:async\s+def|def|class)\s+[A-Za-z_][A-Za-z0-9_]*")
MARKDOWN_HEADING_PATTERN = re.compile(r"^#{1,6}\s+")
TOKEN_PATTERN = re.compile(r"[a-z0-9_]+")
STACK_TRACE_PATH_PATTERN = re.compile(r"([A-Za-z0-9_./\\-]+\.[A-Za-z0-9_]+)")
IMPORT_PATTERN = re.compile(r"^\s*(?:from\s+([A-Za-z0-9_.]+)\s+import|import\s+([A-Za-z0-9_.,\s]+))")
FUNCTION_PATTERN = re.compile(r"^\s*(?:async\s+def|def)\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(")
CLASS_PATTERN = re.compile(r"^\s*class\s+([A-Za-z_][A-Za-z0-9_]*)")


def _repo_root(repo_id: str) -> Path:
    return settings.storage_root / repo_id


def _metadata_path(repo_id: str) -> Path:
    return _repo_root(repo_id) / ".repo-metadata.json"


def _normalize_tokens(value: str) -> set[str]:
    return {token for token in TOKEN_PATTERN.findall(value.lower()) if len(token) > 1}


def _humanize_language(language: str) -> str:
    return language.replace("_", " ")


def _largest_files(files: list[FileRecord], *, limit: int = 3) -> list[FileRecord]:
    return sorted(files, key=lambda file: (-file.size_bytes, file.path))[:limit]


def _top_languages(files: list[FileRecord], *, limit: int = 3) -> list[str]:
    counts: dict[str, int] = {}
    for file in files:
        counts[file.language] = counts.get(file.language, 0) + 1
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:limit]
    return [language for language, _ in ranked]


def _safe_read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def _module_name(file_path: str) -> str:
    return file_path.removesuffix(".py").replace("/", ".")


def _top_directories(files: list[FileRecord], *, limit: int = 6) -> list[tuple[str, int]]:
    counts: dict[str, int] = {}
    for file in files:
        directory = file.path.split("/")[0] if "/" in file.path else "."
        counts[directory] = counts.get(directory, 0) + 1
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:limit]


def _contains_test_path(path: str) -> bool:
    lowered = path.lower()
    parts = lowered.split("/")
    return any(part in {"test", "tests", "__tests__"} for part in parts) or lowered.startswith("test_") or "/test_" in lowered


def _collect_python_symbols(lines: list[str]) -> tuple[list[str], list[str]]:
    functions: list[str] = []
    classes: list[str] = []

    for line in lines:
        function_match = FUNCTION_PATTERN.match(line)
        if function_match:
            functions.append(function_match.group(1))
            continue

        class_match = CLASS_PATTERN.match(line)
        if class_match:
            classes.append(class_match.group(1))

    return functions, classes


def _scan_files(root: Path) -> list[FileRecord]:
    files: list[FileRecord] = []

    for path in root.rglob("*"):
        if not path.is_file():
            continue

        if any(part in IGNORED_DIRS for part in path.parts):
            continue

        if path.stat().st_size > 2_000_000:
            continue

        rel_path = path.relative_to(root).as_posix()
        suffix = path.suffix.lower()
        language = LANGUAGE_MAP.get(suffix, suffix.lstrip(".") or "text")
        files.append(
            FileRecord(
                path=rel_path,
                language=language,
                size_bytes=path.stat().st_size,
            )
        )

    files.sort(key=lambda item: item.path)
    return files


def _make_chunk(*, file: FileRecord, lines: list[str], start_line: int, end_line: int, kind: str) -> ChunkRecord:
    chunk_lines = lines[start_line - 1 : end_line]
    return ChunkRecord(
        id=f"{file.path}:{start_line}-{end_line}",
        path=file.path,
        language=file.language,
        kind=kind,
        start_line=start_line,
        end_line=end_line,
        line_count=end_line - start_line + 1,
        char_count=sum(len(line) for line in chunk_lines),
    )


def _window_chunks(file: FileRecord, lines: list[str], *, window_size: int = 80) -> list[ChunkRecord]:
    chunks: list[ChunkRecord] = []

    for start_index in range(0, len(lines), window_size):
        end_index = min(start_index + window_size, len(lines))
        chunks.append(
            _make_chunk(
                file=file,
                lines=lines,
                start_line=start_index + 1,
                end_line=end_index,
                kind="window",
            )
        )

    return chunks


def _symbol_chunks(file: FileRecord, lines: list[str], pattern: re.Pattern[str], *, kind: str) -> list[ChunkRecord]:
    boundaries = [index for index, line in enumerate(lines, start=1) if pattern.match(line)]
    if not boundaries:
        return []

    chunks: list[ChunkRecord] = []
    for position, start_line in enumerate(boundaries):
        next_boundary = boundaries[position + 1] if position + 1 < len(boundaries) else len(lines) + 1
        end_line = next_boundary - 1
        if end_line < start_line:
            continue
        chunks.append(_make_chunk(file=file, lines=lines, start_line=start_line, end_line=end_line, kind=kind))

    return chunks


def _markdown_chunks(file: FileRecord, lines: list[str]) -> list[ChunkRecord]:
    boundaries = [index for index, line in enumerate(lines, start=1) if MARKDOWN_HEADING_PATTERN.match(line)]
    if not boundaries:
        return _window_chunks(file, lines, window_size=60)

    if boundaries[0] != 1:
        boundaries.insert(0, 1)

    chunks: list[ChunkRecord] = []
    for position, start_line in enumerate(boundaries):
        next_boundary = boundaries[position + 1] if position + 1 < len(boundaries) else len(lines) + 1
        end_line = next_boundary - 1
        if end_line < start_line:
            continue
        chunks.append(_make_chunk(file=file, lines=lines, start_line=start_line, end_line=end_line, kind="section"))

    return chunks


def _build_chunks(root: Path, files: list[FileRecord]) -> list[ChunkRecord]:
    chunks: list[ChunkRecord] = []

    for file in files:
        if file.language not in WINDOW_CHUNK_LANGUAGES:
            continue

        file_path = root / file.path
        content = _safe_read_text(file_path)
        if not content.strip():
            continue

        lines = content.splitlines()
        if not lines:
            continue

        if file.language == "python":
            file_chunks = _symbol_chunks(file, lines, PYTHON_SYMBOL_PATTERN, kind="symbol")
        elif file.language == "markdown":
            file_chunks = _markdown_chunks(file, lines)
        else:
            file_chunks = []

        if not file_chunks:
            file_chunks = _window_chunks(file, lines)

        chunks.extend(file_chunks)

    return chunks


def _chunk_preview(root: Path, chunk: ChunkRecord, *, max_length: int = 240) -> str:
    file_path = root / chunk.path
    content = _safe_read_text(file_path)
    lines = content.splitlines()
    preview = " ".join(lines[chunk.start_line - 1 : chunk.end_line]).strip()
    preview = re.sub(r"\s+", " ", preview)
    if len(preview) <= max_length:
        return preview
    return f"{preview[: max_length - 3].rstrip()}..."


def _score_chunk(query_tokens: set[str], root: Path, chunk: ChunkRecord) -> float:
    text = _chunk_preview(root, chunk, max_length=2000)
    text_tokens = _normalize_tokens(f"{chunk.path} {chunk.language} {chunk.kind} {text}")
    if not text_tokens:
        return 0.0

    overlap = query_tokens & text_tokens
    if not overlap:
        return 0.0

    return len(overlap) / len(query_tokens)


def _repository_response(
    *,
    repo_id: str,
    name: str,
    source_type: str,
    root: Path,
    source_url: str | None = None,
) -> RepositoryResponse:
    files = _scan_files(root)
    chunks = _build_chunks(root, files)
    languages = sorted({file.language for file in files})
    return RepositoryResponse(
        id=repo_id,
        name=name,
        source_type=source_type,
        source_url=source_url,
        status="ready",
        root_path=str(root),
        file_count=len(files),
        chunk_count=len(chunks),
        languages=languages,
        files=files,
        chunks=chunks,
        created_at=datetime.now(timezone.utc),
    )


def _write_metadata(repo: RepositoryResponse) -> None:
    metadata_path = _metadata_path(repo.id)
    metadata_path.write_text(repo.model_dump_json(indent=2), encoding="utf-8")


def _read_metadata(repo_id: str) -> RepositoryResponse | None:
    metadata_path = _metadata_path(repo_id)
    if not metadata_path.exists():
        return None

    return RepositoryResponse.model_validate(json.loads(metadata_path.read_text(encoding="utf-8")))


def _safe_extract_zip(zip_ref: zipfile.ZipFile, destination: Path) -> None:
    base_path = destination.resolve()

    for member in zip_ref.infolist():
        target_path = (destination / member.filename).resolve()
        if target_path != base_path and base_path not in target_path.parents:
            raise HTTPException(status_code=400, detail="Invalid zip archive")

        zip_ref.extract(member, destination)


async def create_from_upload(name: str | None, archive: UploadFile) -> RepositoryResponse:
    if not archive.filename or not archive.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only .zip archives are supported in Phase 1")

    repo_id = f"repo_{uuid.uuid4().hex[:10]}"
    repo_root = _repo_root(repo_id)
    repo_root.mkdir(parents=True, exist_ok=False)

    archive_path = repo_root / archive.filename
    archive_bytes = await archive.read()
    archive_path.write_bytes(archive_bytes)

    try:
        with zipfile.ZipFile(archive_path, "r") as zip_ref:
            _safe_extract_zip(zip_ref, repo_root)
    except zipfile.BadZipFile as exc:
        shutil.rmtree(repo_root, ignore_errors=True)
        raise HTTPException(status_code=400, detail="Invalid zip archive") from exc

    archive_path.unlink(missing_ok=True)

    extracted_root = _normalize_extracted_root(repo_root)
    response = _repository_response(
        repo_id=repo_id,
        name=name or archive.filename.removesuffix(".zip"),
        source_type="upload",
        root=extracted_root,
    )
    _write_metadata(response)
    return response


def create_from_git(name: str | None, git_url: str) -> RepositoryResponse:
    repo_id = f"repo_{uuid.uuid4().hex[:10]}"
    repo_root = _repo_root(repo_id)

    try:
        subprocess.run(
            ["git", "clone", "--depth", "1", git_url, str(repo_root)],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as exc:
        shutil.rmtree(repo_root, ignore_errors=True)
        detail = exc.stderr.strip() or "Unable to clone repository"
        raise HTTPException(status_code=400, detail=detail) from exc

    repo_name = name or Path(git_url).stem
    response = _repository_response(
        repo_id=repo_id,
        name=repo_name,
        source_type="git",
        root=repo_root,
        source_url=git_url,
    )
    _write_metadata(response)
    return response


def get_repository(repo_id: str) -> RepositoryResponse:
    metadata = _read_metadata(repo_id)
    if metadata is not None:
        return metadata

    repo_root = _repo_root(repo_id)
    if not repo_root.exists():
        raise HTTPException(status_code=404, detail="Repository not found")

    return _repository_response(
        repo_id=repo_id,
        name=repo_id,
        source_type="upload",
        root=repo_root,
    )


def query_repository(repo_id: str, query: str, *, limit: int = 5) -> QueryResponse:
    repository = get_repository(repo_id)
    query_tokens = _normalize_tokens(query)
    if not query_tokens:
        return QueryResponse(repo_id=repo_id, query=query, total_matches=0, matches=[])

    root = Path(repository.root_path)
    scored_matches: list[QueryMatch] = []

    for chunk in repository.chunks:
        score = _score_chunk(query_tokens, root, chunk)
        if score <= 0:
            continue

        scored_matches.append(
            QueryMatch(
                chunk_id=chunk.id,
                path=chunk.path,
                language=chunk.language,
                kind=chunk.kind,
                start_line=chunk.start_line,
                end_line=chunk.end_line,
                score=round(score, 3),
                preview=_chunk_preview(root, chunk),
            )
        )

    scored_matches.sort(key=lambda match: (-match.score, match.path, match.start_line))
    return QueryResponse(
        repo_id=repo_id,
        query=query,
        total_matches=len(scored_matches),
        matches=scored_matches[:limit],
    )


def explain_repository(repo_id: str) -> ExplainResponse:
    repository = get_repository(repo_id)
    top_languages = _top_languages(repository.files)
    largest_files = _largest_files(repository.files)
    docs_count = sum(1 for file in repository.files if file.language == "markdown")
    symbol_chunks = sum(1 for chunk in repository.chunks if chunk.kind == "symbol")

    summary = (
        f"{repository.name} contains {repository.file_count} indexed files across "
        f"{len(repository.languages)} detected languages, with {repository.chunk_count} prepared chunks for retrieval. "
        f"The largest concentration of source files is in {', '.join(_humanize_language(language) for language in top_languages) or 'mixed formats'}."
    )

    key_points = [
        f"Top languages: {', '.join(_humanize_language(language) for language in top_languages) or 'unknown' }.",
        f"Documentation coverage: {docs_count} markdown files indexed.",
        f"Structured code chunks: {symbol_chunks} symbol-based chunks extracted for code navigation.",
    ]

    if largest_files:
        key_points.append(
            "Largest files: "
            + ", ".join(f"{file.path} ({file.size_bytes} bytes)" for file in largest_files)
            + "."
        )

    return ExplainResponse(repo_id=repo_id, summary=summary, key_points=key_points)


def debug_stack_trace(repo_id: str, stack_trace: str, *, limit: int = 5) -> DebugResponse:
    extracted_paths = STACK_TRACE_PATH_PATTERN.findall(stack_trace)
    path_terms = [Path(path).name for path in extracted_paths[:5]]
    query_parts = [stack_trace, *path_terms]
    diagnostic_query = " ".join(part.strip() for part in query_parts if part.strip())
    query_response = query_repository(repo_id, diagnostic_query, limit=limit)

    return DebugResponse(
        repo_id=repo_id,
        diagnostic_query=diagnostic_query,
        total_matches=query_response.total_matches,
        matches=query_response.matches,
    )


def generate_architecture(repo_id: str) -> ArchitectureResponse:
    repository = get_repository(repo_id)
    top_directories = _top_directories(repository.files)
    top_languages = _top_languages(repository.files)

    nodes = [ArchitectureNode(id="repo", label=repository.name, kind="repository")]
    edges: list[ArchitectureEdge] = []

    for directory, count in top_directories:
        node_id = f"dir:{directory}"
        label = f"{directory} ({count})" if directory != "." else f"root ({count})"
        nodes.append(ArchitectureNode(id=node_id, label=label, kind="directory"))
        edges.append(ArchitectureEdge(source="repo", target=node_id, relationship="contains"))

    diagram_lines = ["graph TD", f'    repo["{repository.name}"]']
    for directory, count in top_directories:
        node_id = f"dir_{directory.replace('-', '_').replace('.', 'root')}"
        label = f"{directory} ({count} files)" if directory != "." else f"root ({count} files)"
        diagram_lines.append(f'    {node_id}["{label}"]')
        diagram_lines.append(f"    repo --> {node_id}")

    summary = (
        f"{repository.name} is organized around {len(top_directories)} primary top-level areas. "
        f"The busiest areas are {', '.join(directory for directory, _ in top_directories[:3]) or 'the repository root'}, "
        f"and the dominant implementation languages are {', '.join(_humanize_language(language) for language in top_languages) or 'mixed formats'}."
    )

    return ArchitectureResponse(
        repo_id=repo_id,
        summary=summary,
        diagram="\n".join(diagram_lines),
        nodes=nodes,
        edges=edges,
    )


def scan_code_smells(repo_id: str, *, limit: int = 25) -> SmellResponse:
    repository = get_repository(repo_id)
    root = Path(repository.root_path)
    smells: list[SmellRecord] = []
    python_modules = {
        _module_name(file.path): file.path
        for file in repository.files
        if file.language == "python" and not file.path.endswith("/__init__.py")
    }

    for file in repository.files:
        file_path = root / file.path
        content = _safe_read_text(file_path)
        lines = content.splitlines()

        if file.size_bytes > 15_000:
            smells.append(
                SmellRecord(
                    id=f"{file.path}:large-file",
                    path=file.path,
                    category="large-file",
                    severity="medium",
                    detail=f"Large file detected at {file.size_bytes} bytes, which may be harder to navigate and maintain.",
                )
            )

        if len(lines) > 250:
            smells.append(
                SmellRecord(
                    id=f"{file.path}:long-file",
                    path=file.path,
                    category="long-file",
                    severity="medium",
                    detail=f"Long file detected with {len(lines)} lines.",
                )
            )

        if file.language == "python":
            for line_number, line in enumerate(lines, start=1):
                stripped = line.strip()
                if len(line) > 120:
                    smells.append(
                        SmellRecord(
                            id=f"{file.path}:{line_number}:long-line",
                            path=file.path,
                            category="long-line",
                            severity="low",
                            line=line_number,
                            detail="Line exceeds 120 characters and may be harder to read.",
                        )
                    )

                if stripped in {"pass", "..."}:
                    smells.append(
                        SmellRecord(
                            id=f"{file.path}:{line_number}:placeholder",
                            path=file.path,
                            category="placeholder",
                            severity="medium",
                            line=line_number,
                            detail="Placeholder implementation found.",
                        )
                    )

                if "print(" in line:
                    smells.append(
                        SmellRecord(
                            id=f"{file.path}:{line_number}:print-debug",
                            path=file.path,
                            category="print-debug",
                            severity="low",
                            line=line_number,
                            detail="Potential debug print statement found.",
                        )
                    )

                match = IMPORT_PATTERN.match(line)
                if match:
                    module = match.group(1) or match.group(2) or ""
                    for candidate in [part.strip().split(".")[0] for part in module.split(",") if part.strip()]:
                        if candidate == file.path.split("/")[0]:
                            continue
                    imported_module = (match.group(1) or "").strip()
                    if imported_module and imported_module in python_modules and python_modules[imported_module] == file.path:
                        smells.append(
                            SmellRecord(
                                id=f"{file.path}:{line_number}:self-import",
                                path=file.path,
                                category="self-import",
                                severity="high",
                                line=line_number,
                                detail="Module appears to import itself.",
                            )
                        )

    smells.sort(key=lambda smell: ({"high": 0, "medium": 1, "low": 2}[smell.severity], smell.path, smell.line or 0, smell.category))
    return SmellResponse(repo_id=repo_id, total_smells=len(smells), smells=smells[:limit])


def suggest_refactors(repo_id: str, *, limit: int = 12) -> RefactorResponse:
    repository = get_repository(repo_id)
    root = Path(repository.root_path)
    suggestions: list[RefactorSuggestion] = []

    for file in repository.files:
        file_path = root / file.path
        content = _safe_read_text(file_path)
        lines = content.splitlines()
        functions, classes = _collect_python_symbols(lines) if file.language == "python" else ([], [])

        if len(lines) > 250:
            suggestions.append(
                RefactorSuggestion(
                    id=f"{file.path}:split-long-file",
                    path=file.path,
                    title="Split oversized module",
                    priority="high",
                    rationale=f"This file has {len(lines)} lines, which makes ownership and navigation harder.",
                    suggested_change="Extract cohesive helpers or feature areas into smaller modules with narrower responsibilities.",
                )
            )

        if len(functions) >= 8:
            suggestions.append(
                RefactorSuggestion(
                    id=f"{file.path}:function-cluster",
                    path=file.path,
                    title="Group related functions",
                    priority="medium",
                    rationale=f"This module exposes {len(functions)} top-level functions, which may indicate mixed responsibilities.",
                    suggested_change="Review whether related functions should move behind a service object, dedicated utility module, or feature-specific package.",
                )
            )

        if len(classes) >= 3 and len(functions) >= 6:
            suggestions.append(
                RefactorSuggestion(
                    id=f"{file.path}:mixed-abstractions",
                    path=file.path,
                    title="Separate orchestration from domain logic",
                    priority="medium",
                    rationale="The file mixes several classes with many standalone functions, which often blurs abstraction boundaries.",
                    suggested_change="Move low-level helpers away from orchestration code so classes and procedural utilities are easier to reason about independently.",
                )
            )

        if file.language in {"typescript", "javascript"} and file.size_bytes > 18_000:
            suggestions.append(
                RefactorSuggestion(
                    id=f"{file.path}:large-frontend-file",
                    path=file.path,
                    title="Break up large frontend module",
                    priority="medium",
                    rationale=f"This frontend file is {file.size_bytes} bytes, which usually means UI state, rendering, and network logic are coupled.",
                    suggested_change="Extract data loading, presentation sections, and repeated UI blocks into smaller components or hooks.",
                )
            )

    suggestions.sort(key=lambda suggestion: ({"high": 0, "medium": 1, "low": 2}[suggestion.priority], suggestion.path, suggestion.title))
    summary = (
        f"Generated {min(len(suggestions), limit)} refactor suggestions from file size, module shape, and language-specific heuristics. "
        f"The current pass prioritizes oversized modules and files that appear to mix multiple responsibilities."
    )

    return RefactorResponse(repo_id=repo_id, summary=summary, suggestions=suggestions[:limit])


def generate_test_candidates(repo_id: str, *, limit: int = 12) -> TestGenerationResponse:
    repository = get_repository(repo_id)
    root = Path(repository.root_path)
    candidates: list[TestCandidate] = []
    has_explicit_tests = any(_contains_test_path(file.path) for file in repository.files)

    for file in repository.files:
        if file.language != "python" or _contains_test_path(file.path):
            continue

        file_path = root / file.path
        lines = _safe_read_text(file_path).splitlines()
        functions, classes = _collect_python_symbols(lines)

        for function_name in functions[:3]:
            if function_name.startswith("_"):
                continue
            candidates.append(
                TestCandidate(
                    id=f"{file.path}:{function_name}:unit",
                    path=file.path,
                    target=function_name,
                    test_type="unit",
                    rationale="Top-level function looks like reusable behavior that can be validated with direct input and output assertions.",
                    suggested_cases=[
                        "happy path with representative inputs",
                        "edge case with empty or minimal input",
                        "error handling for invalid input or missing resources",
                    ],
                )
            )

        for class_name in classes[:2]:
            candidates.append(
                TestCandidate(
                    id=f"{file.path}:{class_name}:behavior",
                    path=file.path,
                    target=class_name,
                    test_type="behavior",
                    rationale="Class-based behavior usually benefits from state transition or contract-focused tests.",
                    suggested_cases=[
                        "initialization with valid configuration",
                        "main behavior with expected state changes",
                        "failure mode when dependencies or inputs are invalid",
                    ],
                )
            )

    candidates.sort(key=lambda candidate: (candidate.path, candidate.target, candidate.test_type))

    coverage_note = "Existing test directories were detected." if has_explicit_tests else "No explicit test directories were detected yet."
    summary = (
        f"Generated {min(len(candidates), limit)} test targets from discovered Python functions and classes. "
        f"{coverage_note} This pass suggests high-value unit and behavior tests before full LLM-based test synthesis."
    )

    return TestGenerationResponse(repo_id=repo_id, summary=summary, candidates=candidates[:limit])


def _normalize_extracted_root(repo_root: Path) -> Path:
    children = [child for child in repo_root.iterdir() if child.name != ".DS_Store"]
    if len(children) == 2:
        archive_file = next((child for child in children if child.is_file()), None)
        nested_dir = next((child for child in children if child.is_dir()), None)
        if archive_file and nested_dir:
            return nested_dir

    if len(children) == 1 and children[0].is_dir():
        return children[0]

    return repo_root
