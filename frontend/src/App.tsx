import React, { useState, useEffect } from 'react';
import { SettingsPanel } from './components/SettingsPanel';
import { ChatInterface } from './components/ChatInterface';
import { ProcessVisualizer } from './components/ProcessVisualizer';
import { CitationDrawer } from './components/CitationDrawer';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  steps?: any[];
  citations?: any[];
}

function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  
  // Settings & Status
  const [provider, setProvider] = useState('ollama');
  const [model, setModel] = useState('llama3.1:8b');
  const [status, setStatus] = useState<any>(null);
  
  // Execution visualizer steps for the active query
  const [activeSteps, setActiveSteps] = useState<any[]>([]);
  
  // Citation Drawer modal state
  const [activeCitation, setActiveCitation] = useState<any | null>(null);

  // Fetch status on startup
  const fetchStatus = async () => {
    try {
      const res = await fetch('/api/status');
      const data = await res.json();
      setStatus(data);
      if (data.llm_provider) {
        setProvider(data.llm_provider);
      }
      if (data.ollama_model) {
        setModel(data.ollama_model);
      }
    } catch (e) {
      console.error('Failed to load system status:', e);
    }
  };

  useEffect(() => {
    fetchStatus();
  }, []);

  const handleSettingsChange = async (newProvider: string, newModel: string) => {
    setProvider(newProvider);
    setModel(newModel);
    try {
      const res = await fetch('/api/settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          llm_provider: newProvider,
          ollama_model: newModel
        })
      });
      const data = await res.json();
      if (data.success) {
        fetchStatus();
      }
    } catch (e) {
      console.error('Failed to save settings:', e);
    }
  };

  const handleChatSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userQuery = input.trim();
    setInput('');
    setLoading(true);
    setActiveSteps([]); // Clear previous steps
    
    // Add user message
    const updatedMessages = [...messages, { role: 'user' as const, content: userQuery }];
    setMessages(updatedMessages);

    // Format chat history for backend (ReAct loop needs to read previous questions/answers)
    const history = messages.map(m => ({
      role: m.role,
      content: m.content
    }));

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query: userQuery,
          history: history
        })
      });
      
      const data = await response.json();
      
      if (data.success) {
        setMessages(prev => [
          ...prev, 
          { 
            role: 'assistant', 
            content: data.answer,
            citations: data.citations,
            steps: data.steps
          }
        ]);
        setActiveSteps(data.steps || []);
      } else {
        setMessages(prev => [
          ...prev,
          {
            role: 'assistant',
            content: `❌ Reasoning Failure: ${data.error || 'The analyst agent was unable to formulate an answer.'}`
          }
        ]);
        setActiveSteps(data.steps || []);
      }
    } catch (err) {
      setMessages(prev => [
        ...prev,
        {
          role: 'assistant',
          content: '❌ API Connection Error: Failed to communicate with the FastAPI backend server.'
        }
      ]);
    } finally {
      setLoading(false);
      fetchStatus(); // Refresh stat counts
    }
  };

  return (
    <div className="app-container">
      {/* Left Sidebar: System Dashboard info */}
      <aside className="sidebar">
        <div className="brand-section">
          <span className="brand-logo">📊</span>
          <h1 className="brand-name">Aura Analyst</h1>
        </div>

        <div className="stats-panel">
          {/* AI Settings */}
          <SettingsPanel 
            provider={provider} 
            model={model} 
            onSettingsChange={handleSettingsChange}
            status={status}
          />
          
          {/* Quick Database Stats overview cards */}
          {status?.db_record_counts && !status.db_record_counts.error && (
            <div className="stat-group" style={{ marginTop: 12 }}>
              <div className="stat-group-title">Database Records</div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', fontSize: '11px', marginTop: '6px' }}>
                <div style={{ padding: '6px', border: '1px solid var(--border-color)', borderRadius: '4px', textAlign: 'center' }}>
                  <div style={{ color: 'var(--text-muted)' }}>Ledgers</div>
                  <div style={{ fontWeight: 600, fontSize: '13px', marginTop: '2px' }}>{status.db_record_counts.ledger_entries}</div>
                </div>
                <div style={{ padding: '6px', border: '1px solid var(--border-color)', borderRadius: '4px', textAlign: 'center' }}>
                  <div style={{ color: 'var(--text-muted)' }}>Transactions</div>
                  <div style={{ fontWeight: 600, fontSize: '13px', marginTop: '2px' }}>{status.db_record_counts.transactions}</div>
                </div>
              </div>
            </div>
          )}
        </div>
      </aside>

      {/* Main Workspace: Chat Interface + Process Visualizer split */}
      <main className="workspace-container">
        {/* Center: Conversation feed */}
        <ChatInterface
          messages={messages}
          input={input}
          setInput={setInput}
          onSubmit={handleChatSubmit}
          loading={loading}
          onCitationClick={(citation) => setActiveCitation(citation)}
        />

        {/* Right Panel: ReAct step-by-step visual logs */}
        <section className="helper-sidebar">
          <ProcessVisualizer steps={activeSteps} loading={loading} />
        </section>
      </main>

      {/* Citation overlay modal drawer */}
      <CitationDrawer 
        citation={activeCitation} 
        onClose={() => setActiveCitation(null)} 
      />
    </div>
  );
}

export default App;
