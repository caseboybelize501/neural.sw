import React, { useState, useEffect } from 'react';
import * as d3 from 'd3';

const IRVisualizer = () => {
  const [irData, setIrData] = useState(null);
  const [jobId, setJobId] = useState('');
  
  useEffect(() => {
    if (jobId) {
      fetchIRData();
    }
  }, [jobId]);

  const fetchIRData = async () => {
    try {
      const response = await fetch(`/api/compile/${jobId}`);
      const data = await response.json();
      setIrData(data.ir);
      visualizeIR(data.ir);
    } catch (error) {
      console.error('Error fetching IR data:', error);
    }
  };

  const visualizeIR = (ir) => {
    // Clear previous visualization
    d3.select('#workflow-graph').selectAll('*').remove();
    
    if (!ir || !ir.steps || ir.steps.length === 0) return;
    
    const width = 800;
    const height = 600;
    
    const svg = d3.select('#workflow-graph')
      .append('svg')
      .attr('width', width)
      .attr('height', height);
    
    // Create nodes and links
    const nodes = ir.steps.map((step, i) => ({
      id: step.step_id,
      name: step.operation || step.step_type,
      x: (i % 3) * 250 + 100,
      y: Math.floor(i / 3) * 150 + 100
    }));
    
    const links = [];
    for (let i = 0; i < nodes.length - 1; i++) {
      links.push({ source: nodes[i].id, target: nodes[i+1].id });
    }
    
    // Add links
    svg.selectAll('.link')
      .data(links)
      .enter()
      .append('line')
      .attr('class', 'link')
      .attr('x1', d => nodes.find(n => n.id === d.source).x)
      .attr('y1', d => nodes.find(n => n.id === d.source).y)
      .attr('x2', d => nodes.find(n => n.id === d.target).x)
      .attr('y2', d => nodes.find(n => n.id === d.target).y);
    
    // Add nodes
    const node = svg.selectAll('.node')
      .data(nodes)
      .enter()
      .append('g')
      .attr('class', 'node')
      .attr('transform', d => `translate(${d.x},${d.y})`);
    
    node.append('circle')
      .attr('r', 20)
      .attr('fill', '#4a90e2');
    
    node.append('text')
      .attr('text-anchor', 'middle')
      .attr('dy', 5)
      .text(d => d.name);
  };

  return (
    <div className="ir-visualizer">
      <h1>Workflow IR Visualizer</h1>
      
      <div className="input-section">
        <label>Enter Job ID:</label>
        <input 
          type="text" 
          value={jobId}
          onChange={(e) => setJobId(e.target.value)}
          placeholder="Enter job ID to visualize"
        />
        <button onClick={fetchIRData}>Visualize</button>
      </div>
      
      <div id="workflow-graph"></div>
    </div>
  );
};

export default IRVisualizer;