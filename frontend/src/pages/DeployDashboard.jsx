import React, { useState, useEffect } from 'react';

const DeployDashboard = () => {
  const [workflows, setWorkflows] = useState([]);
  const [selectedWorkflow, setSelectedWorkflow] = useState(null);
  
  useEffect(() => {
    fetchWorkflows();
  }, []);

  const fetchWorkflows = async () => {
    try {
      const response = await fetch('/api/workflows');
      const data = await response.json();
      setWorkflows(data);
    } catch (error) {
      console.error('Error fetching workflows:', error);
    }
  };

  const handlePause = async (workflowId) => {
    try {
      await fetch(`/api/workflows/${workflowId}/pause`, { method: 'POST' });
      fetchWorkflows(); // Refresh list
    } catch (error) {
      console.error('Error pausing workflow:', error);
    }
  };

  const handleConfirmDeploy = async (jobId) => {
    try {
      await fetch(`/api/compile/${jobId}/confirm`, { method: 'POST' });
      fetchWorkflows(); // Refresh list
    } catch (error) {
      console.error('Error confirming deployment:', error);
    }
  };

  return (
    <div className="deploy-dashboard">
      <h1>Deployment Dashboard</h1>
      
      <div className="workflows-list">
        <h2>Deployed Workflows</h2>
        {workflows.length === 0 ? (
          <p>No workflows deployed yet.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Status</th>
                <th>Created At</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {workflows.map(workflow => (
                <tr key={workflow.id}>
                  <td>{workflow.id}</td>
                  <td>{workflow.status}</td>
                  <td>{new Date(workflow.created_at).toLocaleString()}</td>
                  <td>
                    <button onClick={() => handlePause(workflow.id)}>Pause</button>
                    <button onClick={() => handleConfirmDeploy(workflow.job_id)}>Confirm Deploy</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <div className="execution-history">
        <h2>Execution History</h2>
        {selectedWorkflow && (
          <div>
            <h3>{selectedWorkflow.id} Execution Runs</h3>
            {/* Execution history would be displayed here */}
          </div>
        )}
      </div>
    </div>
  );
};

export default DeployDashboard;