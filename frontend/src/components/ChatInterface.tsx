import React, { useRef, useEffect } from 'react';
import { Send, User, Bot, FileText, Database, Activity } from 'lucide-react';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  steps?: any[];
  citations?: any[];
}

interface ChatInterfaceProps {
  messages: Message[];
  input: string;
  setInput: (val: string) => void;
  onSubmit: (e: React.FormEvent) => void;
  loading: boolean;
  onCitationClick: (citation: any) => void;
}

export const ChatInterface: React.FC<ChatInterfaceProps> = ({
  messages,
  input,
  setInput,
  onSubmit,
  loading,
  onCitationClick
}) => {
  const messageEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messageEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  // Helper to parse citations out of the text and replace them with interactive elements
  const renderMessageContent = (content: string, citations: any[] = []) => {
    // Regex matches [Doc: file.md#Rule] or [SQL: table] or [ML: metric]
    const tagRegex = /(\[Doc:\s*[^\]]+\]|\[SQL:\s*[^\]]+\]|\[ML:\s*[^\]]+\])/g;
    const parts = content.split(tagRegex);
    
    return parts.map((part, index) => {
      if (part.match(/^\[Doc:\s*(.*?)\]$/)) {
        const docMatch = part.match(/^\[Doc:\s*([^\]#]+)(?:#([^\]]+))?\]$/);
        if (docMatch) {
          const docName = docMatch[1].trim();
          const ruleId = docMatch[2] ? docMatch[2].trim() : '';
          
          // Try to find the full citation object in the message citations list
          const citObj = citations.find(c => c.type === 'RAG Document' && c.source === docName && c.reference === (ruleId || null)) || {
            type: 'RAG Document',
            source: docName,
            reference: ruleId || null,
            snippet: `Fictional policy guideline in ${docName} regarding rule ${ruleId || 'General'}.`
          };
          
          return (
            <span
              key={index}
              className="citation-link"
              onClick={() => onCitationClick(citObj)}
              title="Click to view policy reference"
            >
              <FileText size={10} style={{ marginRight: 3 }} />
              {ruleId || docName}
            </span>
          );
        }
      } else if (part.match(/^\[SQL:\s*(.*?)\]$/)) {
        const tableMatch = part.match(/^\[SQL:\s*([^\]]+)\]$/);
        if (tableMatch) {
          const tableName = tableMatch[1].trim();
          const citObj = citations.find(c => c.type === 'Financial Database' && c.source.includes(tableName)) || {
            type: 'Financial Database',
            source: `Table: ${tableName}`,
            reference: null,
            snippet: `SQL database query results executed on table '${tableName}' to fetch financial numbers.`
          };
          
          return (
            <span
              key={index}
              className="citation-link"
              onClick={() => onCitationClick(citObj)}
              title="Click to view database query details"
            >
              <Database size={10} style={{ marginRight: 3 }} />
              db:{tableName}
            </span>
          );
        }
      } else if (part.match(/^\[ML:\s*(.*?)\]$/)) {
        const mlMatch = part.match(/^\[ML:\s*([^\]]+)\]$/);
        if (mlMatch) {
          const insightKey = mlMatch[1].trim();
          const citObj = citations.find(c => c.type === 'Financial Intelligence ML' && c.source.includes(insightKey)) || {
            type: 'Financial Intelligence ML',
            source: `Model Output: ${insightKey}`,
            reference: null,
            snippet: `Pre-computed financial analytics metrics for ${insightKey} loaded from summary JSON.`
          };
          
          return (
            <span
              key={index}
              className="citation-link"
              onClick={() => onCitationClick(citObj)}
              title="Click to view ML analysis details"
            >
              <Activity size={10} style={{ marginRight: 3 }} />
              ml:{insightKey}
            </span>
          );
        }
      }
      
      // Parse basic markdown elements (bold, bullet lists, newlines)
      return parseSimpleMarkdown(part, index);
    });
  };

  const parseSimpleMarkdown = (text: string, key: number) => {
    // Handle newlines
    const lines = text.split('\n');
    return (
      <React.Fragment key={key}>
        {lines.map((line, lineIdx) => {
          // Check for bullet items
          if (line.trim().startsWith('- ') || line.trim().startsWith('* ')) {
            const listContent = line.replace(/^[-*]\s+/, '');
            return (
              <li key={lineIdx} style={{ marginLeft: '16px', marginBottom: '4px' }}>
                {parseInlineFormatting(listContent)}
              </li>
            );
          }
          // Normal line
          return (
            <div key={lineIdx} style={{ minHeight: line === '' ? '12px' : 'auto', marginBottom: '6px' }}>
              {parseInlineFormatting(line)}
            </div>
          );
        })}
      </React.Fragment>
    );
  };

  const parseInlineFormatting = (text: string) => {
    // Basic bold parsing: **text**
    const boldRegex = /\*\*(.*?)\*\*/g;
    const parts = text.split(boldRegex);
    return parts.map((part, index) => {
      if (index % 2 === 1) {
        return <strong key={index} style={{ fontWeight: 600, color: '#ffffff' }}>{part}</strong>;
      }
      return part;
    });
  };

  return (
    <div className="chat-container">
      <div className="chat-header">
        <div className="chat-title-group">
          <h2 className="chat-title">AI Financial Analyst Desk</h2>
          <span className="chat-subtitle">Grounded Multi-Source Reasoning Engine</span>
        </div>
      </div>

      <div className="message-list">
        {messages.length === 0 && (
          <div style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            height: '100%',
            color: 'var(--text-muted)',
            textAlign: 'center',
            padding: '40px'
          }}>
            <Bot size={48} className="text-emerald" style={{ marginBottom: 16, opacity: 0.8 }} />
            <h3 style={{ color: '#ffffff', marginBottom: 8, fontSize: 18 }}>Welcome to the Analyst Desk</h3>
            <p style={{ maxWidth: '400px', fontSize: 13, lineHeight: 1.5 }}>
              Ask queries requiring structured ledger data, pre-computed machine learning forecasts, or corporate expense policy checks.
            </p>
            <div style={{ 
              marginTop: 20, 
              display: 'flex', 
              flexDirection: 'column', 
              gap: 8, 
              textAlign: 'left', 
              fontSize: 12, 
              border: '1px solid var(--border-color)',
              borderRadius: 8,
              padding: 12,
              backgroundColor: 'rgba(17, 24, 35, 0.3)'
            }}>
              <strong>Sample Queries:</strong>
              <div>• <i>"Who are the top 5 users by wallet balance?"</i></div>
              <div>• <i>"What does the expense policy say about large infrastructure expenses?"</i></div>
              <div>• <i>"Why did spending increase in July, which transactions contributed to it, and was it allowed under travel guidelines?"</i></div>
            </div>
          </div>
        )}

        {messages.map((msg, index) => (
          <div key={index} className={`message-item ${msg.role}`}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4, fontSize: 12, color: 'var(--text-muted)' }}>
              {msg.role === 'user' ? (
                <>
                  <User size={12} />
                  <span>User</span>
                </>
              ) : (
                <>
                  <Bot size={12} className="text-emerald" />
                  <span>AI Analyst</span>
                </>
              )}
            </div>
            
            <div className="message-bubble">
              {msg.role === 'user' ? msg.content : renderMessageContent(msg.content, msg.citations)}
            </div>
          </div>
        ))}
        
        {loading && (
          <div className="message-item assistant">
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4, fontSize: 12, color: 'var(--text-muted)' }}>
              <Bot size={12} className="text-emerald" />
              <span>AI Analyst is researching...</span>
            </div>
            <div className="message-bubble" style={{ display: 'flex', alignItems: 'center', gap: 6, color: 'var(--text-muted)' }}>
              <div style={{ display: 'flex', gap: 4 }}>
                <span className="dot" style={{ animationDelay: '0s' }}>.</span>
                <span className="dot" style={{ animationDelay: '0.2s' }}>.</span>
                <span className="dot" style={{ animationDelay: '0.4s' }}>.</span>
              </div>
            </div>
          </div>
        )}
        <div ref={messageEndRef} />
      </div>

      <div className="input-area">
        <form onSubmit={onSubmit} className="input-form">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Type your financial question here..."
            className="input-textbox"
            disabled={loading}
          />
          <button type="submit" className="input-send-button" disabled={loading || !input.trim()}>
            <Send size={16} />
          </button>
        </form>
      </div>
      
      <style>{`
        .dot {
          animation: dotPulse 1.4s infinite both;
          font-size: 20px;
          line-height: 10px;
          height: 10px;
        }
        @keyframes dotPulse {
          0%, 80%, 100% { opacity: 0.2; }
          40% { opacity: 1; }
        }
      `}</style>
    </div>
  );
};
