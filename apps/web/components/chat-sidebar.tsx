'use client';

import React, { useEffect, useState } from 'react';
import type { ChatSession } from '../lib/types';
import './chat-sidebar.css';

interface ChatSidebarProps {
  repositoryId: string;
  currentSessionId: string | null;
  onSessionSelect: (sessionId: string) => void;
  onNewSession: () => void;
}

export function ChatSidebar({
  repositoryId,
  currentSessionId,
  onSessionSelect,
  onNewSession,
}: ChatSidebarProps) {
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [searchQuery, setSearchQuery] = useState('');

  const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? 'http://localhost:8000';

  useEffect(() => {
    fetchSessions();
  }, [repositoryId]);

  const fetchSessions = async () => {
    setLoading(true);
    setError('');

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/repos/${repositoryId}/chat/sessions`,
      );

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail ?? 'Failed to fetch sessions');
      }

      setSessions(data.sessions || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unexpected error');
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteSession = async (e: React.MouseEvent, sessionId: string) => {
    e.stopPropagation();

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/repos/${repositoryId}/chat/sessions/${sessionId}`,
        {
          method: 'DELETE',
        },
      );

      if (!response.ok) {
        throw new Error('Failed to delete session');
      }

      setSessions(sessions.filter((s) => s.id !== sessionId));
      if (currentSessionId === sessionId) {
        onNewSession();
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unexpected error');
    }
  };

  const filteredSessions = sessions.filter((s) =>
    s.title.toLowerCase().includes(searchQuery.toLowerCase()),
  );

  return (
    <div className="chat-sidebar">
      <div className="sidebar-header">
        <h2>Chat Sessions</h2>
        <button className="new-session-btn" onClick={onNewSession} title="New chat">
          +
        </button>
      </div>

      <div className="sidebar-search">
        <input
          type="text"
          placeholder="Search sessions..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="search-input"
        />
      </div>

      <div className="sessions-list">
        {loading ? (
          <div className="loading-state">
            <p>Loading sessions...</p>
          </div>
        ) : error ? (
          <div className="error-state">
            <p>{error}</p>
          </div>
        ) : filteredSessions.length === 0 ? (
          <div className="empty-state">
            <p>No sessions yet</p>
            <button className="create-btn" onClick={onNewSession}>
              Create one
            </button>
          </div>
        ) : (
          filteredSessions.map((session) => (
            <div
              key={session.id}
              className={`session-item ${
                session.id === currentSessionId ? 'active' : ''
              }`}
              onClick={() => onSessionSelect(session.id)}
            >
              <div className="session-content">
                <div className="session-title">{session.title}</div>
                <div className="session-meta">
                  {session.message_count} messages
                </div>
              </div>
              <button
                className="delete-btn"
                onClick={(e) => handleDeleteSession(e, session.id)}
                title="Delete session"
              >
                ✕
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
