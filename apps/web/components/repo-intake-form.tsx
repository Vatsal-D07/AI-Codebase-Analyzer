'use client';

import { FormEvent, useState } from 'react';

import type { RepositoryRecord } from '../lib/types';


const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? 'http://localhost:8000';


type Props = {
  onRepositoryReady: (repo: RepositoryRecord) => void;
};


export function RepoIntakeForm({ onRepositoryReady }: Props) {
  const [gitUrl, setGitUrl] = useState('');
  const [repoName, setRepoName] = useState('');
  const [uploadName, setUploadName] = useState('');
  const [archive, setArchive] = useState<File | null>(null);
  const [status, setStatus] = useState<string>('');
  const [error, setError] = useState<string>('');
  const [loading, setLoading] = useState<null | 'git' | 'upload'>(null);

  async function handleGitSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading('git');
    setError('');
    setStatus('Cloning repository and building file inventory...');

    try {
      const response = await fetch(`${API_BASE_URL}/api/repos/connect`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          git_url: gitUrl,
          name: repoName || undefined,
        }),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail ?? 'Unable to connect repository');
      }

      setStatus(`Repository ready: ${data.name}`);
      onRepositoryReady(data as RepositoryRecord);
    } catch (submissionError) {
      setError(submissionError instanceof Error ? submissionError.message : 'Unexpected error');
      setStatus('');
    } finally {
      setLoading(null);
    }
  }

  async function handleUploadSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!archive) {
      setError('Select a zip archive first');
      return;
    }

    setLoading('upload');
    setError('');
    setStatus('Uploading archive and building file inventory...');

    try {
      const formData = new FormData();
      formData.append('archive', archive);
      if (uploadName) {
        formData.append('name', uploadName);
      }

      const response = await fetch(`${API_BASE_URL}/api/repos/upload`, {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail ?? 'Unable to upload repository');
      }

      setStatus(`Repository ready: ${data.name}`);
      onRepositoryReady(data as RepositoryRecord);
    } catch (submissionError) {
      setError(submissionError instanceof Error ? submissionError.message : 'Unexpected error');
      setStatus('');
    } finally {
      setLoading(null);
    }
  }

  return (
    <div className="card intake-panel stack">
      <div>
        <h2>Start with a live repository</h2>
        <p className="muted">
          Connect a public Git URL or upload a zip archive. The backend now captures repo metadata, a file inventory,
          and the first pass of chunk boundaries for downstream embeddings.
        </p>
      </div>

      <form className="stack" onSubmit={handleGitSubmit}>
        <input
          className="input"
          placeholder="Repository name (optional)"
          value={repoName}
          onChange={(event) => setRepoName(event.target.value)}
        />
        <input
          className="input"
          placeholder="https://github.com/owner/repo"
          required
          type="url"
          value={gitUrl}
          onChange={(event) => setGitUrl(event.target.value)}
        />
        <button className="button" disabled={loading !== null} type="submit">
          {loading === 'git' ? 'Connecting...' : 'Connect Git Repository'}
        </button>
      </form>

      <form className="stack" onSubmit={handleUploadSubmit}>
        <input
          className="input"
          placeholder="Display name for upload (optional)"
          value={uploadName}
          onChange={(event) => setUploadName(event.target.value)}
        />
        <input
          accept=".zip"
          className="file-input"
          onChange={(event) => setArchive(event.target.files?.[0] ?? null)}
          type="file"
        />
        <button className="button secondary" disabled={loading !== null} type="submit">
          {loading === 'upload' ? 'Uploading...' : 'Upload Repository Zip'}
        </button>
      </form>

      {status ? <div className="status-success">{status}</div> : null}
      {error ? <div className="status-error">{error}</div> : null}
    </div>
  );
}
