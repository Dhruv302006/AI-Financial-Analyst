import React from 'react';
import { X, FileText, Database, Activity } from 'lucide-react';

interface Citation {
  type: string;
  source: string;
  reference: string | null;
  snippet: string;
}

interface CitationDrawerProps {
  citation: Citation | null;
  onClose: () => void;
}

export const CitationDrawer: React.FC<CitationDrawerProps> = ({ citation, onClose }) => {
  if (!citation) return null;

  const getSourceIcon = (type: string) => {
    switch (type) {
      case 'RAG Document':
        return <FileText size={20} className="text-emerald" />;
      case 'Financial Database':
        return <Database size={20} className="text-emerald" />;
      case 'Financial Intelligence ML':
        return <Activity size={20} className="text-emerald" />;
      default:
        return <FileText size={20} className="text-emerald" />;
    }
  };

  return (
    <div className="citation-drawer-overlay" onClick={onClose}>
      <div className="citation-drawer-content" onClick={(e) => e.stopPropagation()}>
        <div className="citation-drawer-header">
          <div>
            <span className="citation-source-type">{citation.type}</span>
            <h2 className="citation-source-title" style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 4 }}>
              {getSourceIcon(citation.type)}
              {citation.reference ? `${citation.source} - ${citation.reference}` : citation.source}
            </h2>
          </div>
          <button className="citation-drawer-close" onClick={onClose}>
            <X size={20} />
          </button>
        </div>
        
        <div className="citation-drawer-body">
          <h4 style={{ fontSize: 13, textTransform: 'uppercase', color: '#9ca3af', marginBottom: 12, fontWeight: 600 }}>
            Source Details / Content
          </h4>
          <div className="citation-snippet-box">
            {citation.snippet}
          </div>
          
          <div style={{ marginTop: 24, padding: 12, border: '1px dashed #1f293d', borderRadius: 8, fontSize: 12, color: '#9ca3af' }}>
            <strong>Citing System:</strong> Grounded response verification engine. 
            This segment maps directly to the verified transactions and policy constraints retrieved during the execution loop.
          </div>
        </div>
      </div>
    </div>
  );
};
