'use client';

import React, { useEffect, useRef, useState } from 'react';
import type { ChatMessage, ChatResponse } from '../lib/types';
import { CodeBlockViewer } from './code-block-viewer';
import './chat-interface.css';

interface ChatInterfaceProps {
  repositoryId: string;
  sessionId: string;
}

export function ChatInterface({ repositoryId, sessionId }: ChatInterfaceProps) {
  const [messages, setMessages] = useState<Array<{ message: ChatMessage; response?: ChatResponse }>>([]);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? 'http://localhost:8000';

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputValue.trim()) return;

    setLoading(true);
    setError('');

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/repos/${repositoryId}/chat/sessions/${sessionId}/messages`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            content: inputValue,
            context_mode: 'auto',
          }),
        },
      );

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail ?? 'Failed to send message');
      }

      setMessages([
        ...messages,
        {
          message: data.message,
          response: data.response,
        },
      ]);
      setInputValue('');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unexpected error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-interface">
      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="chat-empty-state">
            <div className="empty-content">
              <h2>Start chatting about your code</h2>
              <p>Ask questions about code structure, flow, dependencies, and more</p>
              <div className="quick-suggestions">
                <div className="suggestion-group">
                  <p className="suggestion-label">Try asking about:</p>
                  <ul>
                    <li>How does authentication work in this codebase?</li>
                    <li>What are the main entry points?</li>
                    <li>Show me the file structure</li>
                    <li>Explain the data flow in this module</li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        )}

        {messages.map((msg, idx) => (
          <React.Fragment key={idx}>
            {/* User Message */}
            <div className="chat-message user-message">
              <div className="message-content">
                <p>{msg.message.content}</p>
              </div>
            </div>

            {/* Assistant Response */}
            {msg.response && (
              <div className="chat-message assistant-message">
                <div className="message-header">
                  <span className="response-type">{msg.response.response_type}</span>
                  <span className="timestamp">
                    {new Date(msg.response.created_at).toLocaleTimeString()}
                  </span>
                </div>
                <div className="message-content">
                  <p>{msg.response.content}</p>

                  {msg.response.code_sections.length > 0 && (
                    <div className="code-sections">
                      <h4>Code References</h4>
                      {msg.response.code_sections.map((section, idx) => (
                        <CodeBlockViewer
                          key={idx}
                          filePath={section.file_path}
                          startLine={section.start_line}
                          endLine={section.end_line}
                          language={section.language}
                          snippet={section.snippet}
                          explanation={section.explanation}
                          referenceType={section.reference_type}
                        />
                      ))}
                    </div>
                  )}

                  {msg.response.related_files.length > 0 && (
                    <div className="related-files">
                      <h4>Related Files</h4>
                      <ul>
                        {msg.response.related_files.map((file) => (
                          <li key={file}>
                            <code>{file}</code>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {msg.response.execution_path.length > 0 && (
                    <div className="execution-path">
                      <h4>Execution Path</h4>
                      <ol>
                        {msg.response.execution_path.map((step, idx) => (
                          <li key={idx}>{step}</li>
                        ))}
                      </ol>
                    </div>
                  )}

                  {msg.response.architecture_notes && (
                    <div className="architecture-notes">
                      <p>
                        <strong>Architecture Note:</strong> {msg.response.architecture_notes}
                      </p>
                    </div>
                  )}
                </div>
              </div>
            )}
          </React.Fragment>
        ))}

        {loading && (
          <div className="chat-message assistant-message loading">
            <div className="loading-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
            <p>Analyzing your codebase...</p>
          </div>
        )}

        {error && (
          <div className="chat-message error-message">
            <p>{error}</p>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <form className="chat-input-form" onSubmit={handleSendMessage}>
        <textarea
          className="chat-input"
          placeholder="Ask about code structure, flow, dependencies... (Shift+Enter for new line, Enter to send)"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              handleSendMessage(e as any);
            }
          }}
          disabled={loading}
        />
        <button
          type="submit"
          className="send-button"
          disabled={loading || !inputValue.trim()}
        >
          {loading ? 'Sending...' : 'Send'}
        </button>
      </form>
    </div>
  );
}
