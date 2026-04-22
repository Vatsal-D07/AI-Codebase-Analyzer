'use client';

import React from 'react';
import './code-block-viewer.css';

interface CodeBlockViewerProps {
  filePath: string;
  startLine: number;
  endLine: number;
  language: string;
  snippet: string;
  explanation: string;
  referenceType: 'direct' | 'related' | 'dependency';
}

export function CodeBlockViewer({
  filePath,
  startLine,
  endLine,
  language,
  snippet,
  explanation,
  referenceType,
}: CodeBlockViewerProps) {
  const [copied, setCopied] = React.useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(snippet);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const getReferenceTypeColor = () => {
    switch (referenceType) {
      case 'direct':
        return '#d73a49'; // red
      case 'related':
        return '#6f42c1'; // purple
      case 'dependency':
        return '#0069d6'; // blue
      default:
        return '#999';
    }
  };

  // Get a friendly file name for display
  const getFileName = () => {
    return filePath.split('/').pop() || filePath;
  };

  // Get a friendly description based on reference type
  const getReferenceDescription = () => {
    switch (referenceType) {
      case 'direct':
        return 'Main implementation';
      case 'related':
        return 'Related functionality';
      case 'dependency':
        return 'Imported dependency';
      default:
        return 'Code reference';
    }
  };

  return (
    <div className="code-block-viewer">
      <div className="code-header">
        <div className="code-info">
          <span
            className="reference-badge"
            style={{ backgroundColor: getReferenceTypeColor() }}
          >
            {getReferenceDescription()}
          </span>
          <span className="file-path">{getFileName()}</span>
          <span className="line-numbers">
            {startLine}-{endLine}
          </span>
        </div>
        <div className="code-actions">
          <button
            className="copy-button"
            onClick={handleCopy}
            title="Copy code"
          >
            {copied ? '✓ Copied' : 'Copy'}
          </button>
          <a
            href={`#`}
            className="view-link"
            title="View full file"
          >
            View
          </button>
        </div>
      </div>

      <div className="code-explanation">
        <p>{explanation}</p>
      </div>

      <pre className="code-block">
        <code className={`language-${language}`}>
          {snippet}
        </code>
      </pre>
    </div>
  );
}


export function CodeBlockViewer({
  filePath,
  startLine,
  endLine,
  language,
  snippet,
  explanation,
  referenceType,
}: CodeBlockViewerProps) {
  const [copied, setCopied] = React.useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(snippet);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const getReferenceTypeColor = () => {
    switch (referenceType) {
      case 'direct':
        return '#d73a49'; // red
      case 'related':
        return '#6f42c1'; // purple
      case 'dependency':
        return '#0069d6'; // blue
      default:
        return '#999';
    }
  };

  return (
    <div className="code-block-viewer">
      <div className="code-header">
        <div className="code-info">
          <span
            className="reference-badge"
            style={{ backgroundColor: getReferenceTypeColor() }}
          >
            {referenceType}
          </span>
          <span className="file-path">{filePath}</span>
          <span className="line-numbers">
            {startLine}-{endLine}
          </span>
        </div>
        <div className="code-actions">
          <button
            className="copy-button"
            onClick={handleCopy}
            title="Copy code"
          >
            {copied ? '✓ Copied' : 'Copy'}
          </button>
          <a
            href={`#`}
            className="view-link"
            title="View full file"
          >
            View
          </a>
        </div>
      </div>

      <div className="code-explanation">
        <p>{explanation}</p>
      </div>

      <pre className="code-block">
        <code className={`language-${language}`}>
          {snippet}
        </code>
      </pre>
    </div>
  );
}
