import React from 'react';
import { Eye, Database, FileSearch, Sparkles, Brain, Check } from 'lucide-react';

interface Step {
  turn: number;
  thought: string;
  action: string | null;
  arguments: any;
  observation: string | null;
}

interface ProcessVisualizerProps {
  steps: Step[];
  loading: boolean;
}

export const ProcessVisualizer: React.FC<ProcessVisualizerProps> = ({ steps, loading }) => {
  const getToolIcon = (toolName: string | null) => {
    switch (toolName) {
      case 'query_financial_database':
        return <Database size={12} />;
      case 'search_financial_policies':
        return <FileSearch size={12} />;
      case 'get_ml_insights':
        return <Sparkles size={12} />;
      case 'Final Answer':
        return <Check size={12} className="text-emerald" />;
      default:
        return <Brain size={12} />;
    }
  };

  const getToolNameLabel = (toolName: string | null) => {
    switch (toolName) {
      case 'query_financial_database':
        return 'Financial Database Query';
      case 'search_financial_policies':
        return 'RAG Policy Search';
      case 'get_ml_insights':
        return 'Financial ML Telemetry';
      case 'Final Answer':
        return 'Report Generated';
      default:
        return 'Agent Decision Loop';
    }
  };

  return (
    <div style={{ marginTop: 20 }}>
      <h3 className="helper-title">
        <Eye size={16} className="text-emerald" />
        Execution Visualizer
      </h3>
      
      {steps.length === 0 && !loading && (
        <div style={{ fontSize: 13, color: '#9ca3af', padding: 8, fontStyle: 'italic' }}>
          No active query process logs.
        </div>
      )}

      <div className="process-step-list">
        {steps.map((step, idx) => {
          const isDone = !!step.observation || step.action === 'Final Answer';
          return (
            <div key={idx} className="process-step-item">
              <div className={`process-step-indicator ${isDone ? 'done' : 'active'}`}>
                {isDone ? <Check size={10} /> : step.turn}
              </div>
              
              <div className="process-step-content" style={{ width: '100%' }}>
                <div className="process-step-name" style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                  {getToolIcon(step.action)}
                  {getToolNameLabel(step.action)}
                </div>
              
              {step.thought && (
                <div className="process-step-thought" style={{ fontSize: 11, marginTop: 2 }}>
                  {step.thought}
                </div>
              )}

              {step.action === 'query_financial_database' && step.arguments?.sql_query && (
                <pre style={{ 
                  fontFamily: 'var(--font-mono)', 
                  fontSize: 10, 
                  backgroundColor: '#0a0e14', 
                  padding: '6px', 
                  borderRadius: '4px',
                  marginTop: '4px',
                  overflowX: 'auto',
                  border: '1px solid #1f293d'
                }}>
                  {step.arguments.sql_query}
                </pre>
              )}
            </div>
          </div>
        );
      })}
        
        {loading && steps.length > 0 && steps[steps.length - 1].observation && (
          <div className="process-step-item" style={{ borderStyle: 'dashed' }}>
            <div className="process-step-indicator active">
              ...
            </div>
            <div className="process-step-content">
              <div className="process-step-name">Running Agent Reasoning...</div>
              <div className="process-step-thought" style={{ fontSize: 11 }}>Synthesizing observation findings...</div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
