import React from 'react';

function renderInline(text) {
  if (!text) return null;
  const parts = [];
  // Match inline code, bold (**...**), or italic (*...*)
  const pattern = /(`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*)/g;
  let lastIndex = 0;
  let match;
  let key = 0;

  while ((match = pattern.exec(text)) !== null) {
    if (match.index > lastIndex) {
      parts.push(text.slice(lastIndex, match.index));
    }
    const token = match[0];
    if (token.startsWith('`') && token.endsWith('`')) {
      parts.push(
        <code
          key={key++}
          style={{
            backgroundColor: 'rgba(15, 23, 42, 0.08)',
            padding: '0.12rem 0.35rem',
            borderRadius: '4px',
            fontFamily: 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace',
            fontSize: '0.85em',
          }}
        >
          {token.slice(1, -1)}
        </code>
      );
    } else if (token.startsWith('**') && token.endsWith('**')) {
      parts.push(<strong key={key++}>{token.slice(2, -2)}</strong>);
    } else if (token.startsWith('*') && token.endsWith('*')) {
      parts.push(<em key={key++}>{token.slice(1, -1)}</em>);
    }
    lastIndex = pattern.lastIndex;
  }

  if (lastIndex < text.length) {
    parts.push(text.slice(lastIndex));
  }
  return parts;
}

export default function FormattedAIMessage({ content }) {
  if (!content) return null;

  const blocks = [];
  const codeBlockRegex = /```([a-zA-Z0-9_-]*)\n([\s\S]*?)```/g;
  let cursor = 0;
  let match;

  while ((match = codeBlockRegex.exec(content)) !== null) {
    if (match.index > cursor) {
      blocks.push({ type: 'text', value: content.slice(cursor, match.index) });
    }
    blocks.push({ type: 'code', lang: match[1] || 'code', value: match[2].replace(/\n$/, '') });
    cursor = codeBlockRegex.lastIndex;
  }
  if (cursor < content.length) {
    blocks.push({ type: 'text', value: content.slice(cursor) });
  }

  return (
    <div style={{ fontSize: '0.93rem', lineHeight: 1.62, display: 'flex', flexDirection: 'column', gap: '0.55rem' }}>
      {blocks.map((block, bIdx) => {
        if (block.type === 'code') {
          return (
            <div
              key={`code-${bIdx}`}
              style={{
                borderRadius: '8px',
                overflow: 'hidden',
                backgroundColor: '#0f172a',
                color: '#e2e8f0',
                margin: '0.2rem 0',
              }}
            >
              <div
                style={{
                  fontSize: '0.72rem',
                  textTransform: 'uppercase',
                  letterSpacing: '0.04em',
                  padding: '0.35rem 0.75rem',
                  backgroundColor: 'rgba(255,255,255,0.06)',
                  color: '#94a3b8',
                }}
              >
                {block.lang}
              </div>
              <pre
                style={{
                  margin: 0,
                  padding: '0.75rem',
                  overflowX: 'auto',
                  fontFamily: 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace',
                  fontSize: '0.84rem',
                  lineHeight: 1.5,
                }}
              >
                <code>{block.value}</code>
              </pre>
            </div>
          );
        }

        const lines = block.value.split('\n');
        const elements = [];
        let listItems = [];
        let listType = null;

        const flushList = (keyPrefix) => {
          if (listItems.length === 0) return;
          if (listType === 'ol') {
            elements.push(
              <ol key={`${keyPrefix}-ol`} style={{ margin: '0.2rem 0', paddingLeft: '1.35rem', display: 'flex', flexDirection: 'column', gap: '0.3rem' }}>
                {listItems.map((item, idx) => (
                  <li key={idx}>{renderInline(item)}</li>
                ))}
              </ol>
            );
          } else {
            elements.push(
              <ul key={`${keyPrefix}-ul`} style={{ margin: '0.2rem 0', paddingLeft: '1.35rem', display: 'flex', flexDirection: 'column', gap: '0.3rem' }}>
                {listItems.map((item, idx) => (
                  <li key={idx}>{renderInline(item)}</li>
                ))}
              </ul>
            );
          }
          listItems = [];
          listType = null;
        };

        lines.forEach((rawLine, lIdx) => {
          const line = rawLine.trimEnd();
          const key = `b${bIdx}-l${lIdx}`;

          if (!line.trim()) {
            flushList(key);
            return;
          }

          const headingMatch = line.match(/^(#{1,3})\s+(.+)$/);
          if (headingMatch) {
            flushList(key);
            const level = headingMatch[1].length;
            const sizes = { 1: '1.12rem', 2: '1.04rem', 3: '0.97rem' };
            elements.push(
              <div
                key={key}
                style={{
                  fontWeight: 700,
                  fontSize: sizes[level] || '0.97rem',
                  marginTop: '0.35rem',
                  color: 'var(--color-text-primary, inherit)',
                }}
              >
                {renderInline(headingMatch[2])}
              </div>
            );
            return;
          }

          const ulMatch = line.match(/^[-*]\s+(.+)$/);
          if (ulMatch) {
            if (listType && listType !== 'ul') flushList(key);
            listType = 'ul';
            listItems.push(ulMatch[1]);
            return;
          }

          const olMatch = line.match(/^\d+\.\s+(.+)$/);
          if (olMatch) {
            if (listType && listType !== 'ol') flushList(key);
            listType = 'ol';
            listItems.push(olMatch[1]);
            return;
          }

          const quoteMatch = line.match(/^>\s+(.+)$/);
          if (quoteMatch) {
            flushList(key);
            elements.push(
              <blockquote
                key={key}
                style={{
                  margin: '0.25rem 0',
                  paddingLeft: '0.75rem',
                  borderLeft: '3px solid var(--color-primary, #1b4332)',
                  opacity: 0.9,
                }}
              >
                {renderInline(quoteMatch[1])}
              </blockquote>
            );
            return;
          }

          flushList(key);
          elements.push(
            <p key={key} style={{ margin: 0 }}>
              {renderInline(line)}
            </p>
          );
        });

        flushList(`b${bIdx}-end`);
        return <React.Fragment key={`blk-${bIdx}`}>{elements}</React.Fragment>;
      })}
    </div>
  );
}
