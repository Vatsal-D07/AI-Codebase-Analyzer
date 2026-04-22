'use client';

import Link from 'next/link';
import { useSearchParams } from 'next/navigation';
import React, { Suspense, useEffect, useState } from 'react';
import './chat.css';
import { ChatSidebar } from '../../components/chat-sidebar';
import { ChatInterface } from '../../components/chat-interface';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? 'http://localhost:8000';

function ChatPageContent() {
  const searchParams = useSearchParams();
  const repoId = searchParams.get('repo_id');
  const [currentSessionId, setCurrentSessionId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (repoId) {
      createNewSession();
    }
  }, [repoId]);

  const createNewSession = async () => {
    if (!repoId) return;

    setLoading(true);
    setError('');

    try {
      const response = await fetch(`${API_BASE_URL}/api/repos/${repoId}/chat/sessions`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          title: `Chat session - ${new Date().toLocaleString()}`,
        }),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail ?? 'Failed to create session');
      }

      setCurrentSessionId(data.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unexpected error');
    } finally {
      setLoading(false);
    }
  };

  if (!repoId) {
    return (
      <main className="chat-page empty">
        <div className="empty-state-container">
          <h1>No Repository Selected</h1>
          <p>Please select a repository first to start chatting about your code.</p>
          <Link href="/" className="button">
            Back to Dashboard
          </Link>
        </div>
      </main>
    );
  }

  return (
    <main className="chat-page">
      <div className="chat-header">
        <div className="header-content">
          <Link href={`/?repo_id=${repoId}`} className="back-link">
            ← Back to Repository
          </Link>
          <h1>Code Chat Assistant</h1>
          <p>Ask detailed questions about your codebase and get instant answers</p>
        </div>
      </div>

      <div className="chat-container">
        <ChatSidebar
          repositoryId={repoId}
          currentSessionId={currentSessionId}
          onSessionSelect={setCurrentSessionId}
          onNewSession={createNewSession}
        />

        <div className="chat-main">
          {error && <div className="page-error">{error}</div>}

          {loading || !currentSessionId ? (
            <div className="chat-loading">
              <div className="spinner"></div>
              <p>Initializing chat session...</p>
            </div>
          ) : (
            <ChatInterface repositoryId={repoId} sessionId={currentSessionId} />
          )}
        </div>
      </div>
    </main>
  );
}

export default function ChatPage() {
  return (
    <Suspense fallback={
      <main className="chat-page">
        <div className="chat-loading">
          <div className="spinner"></div>
          <p>Loading...</p>
        </div>
      </main>
    }>
      <ChatPageContent />
    </Suspense>
  );
}