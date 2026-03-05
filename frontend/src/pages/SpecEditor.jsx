import React, { useState } from 'react';

const SpecEditor = () => {
  const [specText, setSpecText] = useState('');
  const [tokens, setTokens] = useState([]);
  const [isCompiling, setIsCompiling] = useState(false);
  const [jobId, setJobId] = useState(null);

  const handleCompile = async () => {
    if (!specText.trim()) return;
    
    setIsCompiling(true);
    
    try {
      const response = await fetch('/api/compile', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: specText })
      });
      
      const data = await response.json();
      setJobId(data.job_id);
    } catch (error) {
      console.error('Compilation error:', error);
    } finally {
      setIsCompiling(false);
    }
  };

  const handleCheckStatus = async () => {
    if (!jobId) return;
    
    try {
      const response = await fetch(`/api/compile/${jobId}`);
      const data = await response.json();
      console.log('Compilation status:', data);
    } catch (error) {
      console.error('Status check error:', error);
    }
  };

  return (
    <div className="spec-editor">
      <h1>Neural.sw Workflow Compiler</h1>
      <p>Write what you want to happen in plain English. The compiler turns it into running infrastructure.</p>
      
      <div className="editor-section">
        <textarea
          value={specText}
          onChange={(e) => setSpecText(e.target.value)}
          placeholder="Enter your workflow specification here..."
          rows={10}
          cols={80}
        />
        
        <div className="actions">
          <button onClick={handleCompile} disabled={isCompiling || !specText.trim()}>
            {isCompiling ? 'Compiling...' : 'Compile Workflow'}
          </button>
          <button onClick={handleCheckStatus} disabled={!jobId}>Check Status</button>
        </div>
      </div>

      <div className="tokens-preview">
        <h2>Token Preview</h2>
        <pre>{JSON.stringify(tokens, null, 2)}</pre>
      </div>
    </div>
  );
};

export default SpecEditor;