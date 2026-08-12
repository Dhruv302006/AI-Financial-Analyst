import React from 'react';
import { Settings } from 'lucide-react';

interface SettingsPanelProps {
  provider: string;
  model: string;
  onSettingsChange: (provider: string, model: string) => void;
  status: any;
}

export const SettingsPanel: React.FC<SettingsPanelProps> = ({
  provider,
  model,
  onSettingsChange,
  status
}) => {
  const providers = [
    { value: 'ollama', label: 'Local Ollama' }
  ];

  return (
    <div className="stat-group settings-group" style={{ border: 'none', padding: 0 }}>
      <h3 className="helper-title" style={{ marginBottom: 12 }}>
        <Settings size={16} className="text-emerald" />
        AI Engine Config
      </h3>
      
      <div style={{ marginBottom: 12 }}>
        <label style={{ fontSize: 11, color: '#9ca3af', display: 'block', marginBottom: 4 }}>
          LLM Provider
        </label>
        <select
          value={provider}
          onChange={(e) => onSettingsChange(e.target.value, model)}
          className="select-control"
        >
          {providers.map((p) => (
            <option key={p.value} value={p.value}>
              {p.label}
            </option>
          ))}
        </select>
      </div>

      {provider === 'ollama' && (
        <div style={{ marginBottom: 12 }}>
          <label style={{ fontSize: 11, color: '#9ca3af', display: 'block', marginBottom: 4 }}>
            Model Mode
          </label>
          <select
            value={model}
            onChange={(e) => onSettingsChange(provider, e.target.value)}
            className="select-control"
          >
            <option value="llama3.1:8b">Base (Llama 3.1 8B)</option>
            <option value="financial-analyst-ft">Fine-tuned (Llama 3.2 1B)</option>
          </select>
        </div>
      )}

      <div className="stat-group" style={{ marginTop: 8 }}>
        <div className="stat-group-title">System Ingestion Stats</div>
        
        <div className="stat-item">
          <span className="stat-label">Active Engine:</span>
          <span className="stat-value" style={{ textTransform: 'capitalize' }}>{status?.llm_provider || provider}</span>
        </div>
        
        {provider === 'ollama' && (
          <div className="stat-item">
            <span className="stat-label">Local Model:</span>
            <span className="stat-value">{status?.ollama_model || model}</span>
          </div>
        )}
        
        <div className="stat-item">
          <span className="stat-label">Indexed Policies:</span>
          <span className="stat-value success">{status?.indexed_rag_chunks || 0} chunks</span>
        </div>

        <div className="stat-item">
          <span className="stat-label">Database Loaded:</span>
          <span className={`stat-value ${status?.database_connected ? 'success' : ''}`}>
            {status?.database_connected ? 'Connected' : 'Disconnected'}
          </span>
        </div>
      </div>
    </div>
  );
};
