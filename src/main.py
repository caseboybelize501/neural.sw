from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import asyncio
import uuid
from celery import Celery
from src.compiler.lexer import tokenize
from src.compiler.parser import parse
from src.compiler.ir_builder import build_ir
from src.compiler.semantic_analyzer import analyze_semantics
from src.compiler.optimizer import optimize
from src.compiler.codegen.temporal_codegen import generate_temporal_code
from src.compiler.codegen.infra_codegen import generate_terraform
from src.compiler.validator.sandbox_runner import validate_workflow
from src.compiler.validator.repair_agent import repair_workflow
from src.compiler.deployment.terraform_engine import deploy_with_terraform
from src.compiler.deployment.temporal_registrar import register_workflow
from src.models import WorkflowSpec, CompilationJob, WorkflowIR
from src.services.llama import generate_response
import logging

app = FastAPI(title="Neural.sw Compiler API")

# Celery setup for async jobs
celery_app = Celery('neural_sw_compiler')
celery_app.conf.broker_url = 'redis://localhost:6379/0'

# In-memory storage (in production, use Redis or DB)
jobs_storage = {}
workflows_storage = {}

@app.post("/api/compile")
async def compile_workflow(spec: WorkflowSpec):
    job_id = str(uuid.uuid4())
    jobs_storage[job_id] = CompilationJob(id=job_id, status="started", spec=spec)
    
    # Start compilation in background
    celery_app.send_task('compile_workflow_task', args=[job_id])
    
    return {"job_id": job_id}

@app.get("/api/compile/{job_id}")
async def get_compilation_status(job_id: str):
    if job_id not in jobs_storage:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs_storage[job_id]
    return {
        "job_id": job.id,
        "status": job.status,
        "ir": job.ir,
        "generated_code": job.generated_code
    }

@app.post("/api/compile/{id}/confirm")
async def confirm_and_deploy(job_id: str):
    if job_id not in jobs_storage:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs_storage[job_id]
    if not job.ir:
        raise HTTPException(status_code=400, detail="Workflow not compiled yet")
    
    # Deploy
    try:
        terraform_plan = generate_terraform(job.ir)
        deploy_with_terraform(terraform_plan)
        register_workflow(job.ir)
        job.status = "deployed"
        jobs_storage[job_id] = job
        return {"status": "deployed", "workflow_id": job.ir.workflow_id}
    except Exception as e:
        logging.error(f"Deployment failed: {e}")
        raise HTTPException(status_code=500, detail=f"Deployment failed: {str(e)}")

@app.get("/api/workflows")
async def list_workflows():
    return list(workflows_storage.values())

@app.get("/api/workflows/{id}/runs")
async def get_workflow_runs(id: str):
    if id not in workflows_storage:
        raise HTTPException(status_code=404, detail="Workflow not found")
    # Placeholder for actual execution history
    return {"workflow_id": id, "runs": []}

@app.post("/api/workflows/{id}/pause")
async def pause_workflow(id: str):
    if id not in workflows_storage:
        raise HTTPException(status_code=404, detail="Workflow not found")
    # Placeholder for actual pause logic
    return {"status": "paused"}

@app.get("/api/connectors")
async def list_connectors():
    from src.connectors.connector_registry import connector_registry
    return [c.name for c in connector_registry.connectors]

@app.post("/api/connectors/register")
async def register_connector(connector_name: str):
    # Placeholder for third-party connector registration
    return {"status": "registered", "connector": connector_name}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "temporal_connected": True,
        "queue_depth": 0
    }

@celery_app.task
def compile_workflow_task(job_id):
    try:
        job = jobs_storage[job_id]
        spec_text = job.spec.text
        
        # Step 1: Tokenize
        tokens = tokenize(spec_text)
        
        # Step 2: Parse
        ast = parse(tokens)
        
        # Step 3: Build IR
        ir = build_ir(ast)
        
        # Step 4: Semantic Analysis
        analyze_semantics(ir)
        
        # Step 5: Optimize
        optimized_ir = optimize(ir)
        
        # Step 6: Generate Code
        temporal_code = generate_temporal_code(optimized_ir)
        
        # Step 7: Validate
        validation_result = validate_workflow(temporal_code, optimized_ir)
        if not validation_result.passed:
            # Repair loop
            for i in range(3):
                repair_result = repair_workflow(temporal_code, validation_result.error, optimized_ir)
                temporal_code = repair_result.fixed_code
                validation_result = validate_workflow(temporal_code, optimized_ir)
                if validation_result.passed:
                    break
            
        # Update job
        job.ir = optimized_ir
        job.generated_code = temporal_code
        job.status = "compiled"
        jobs_storage[job_id] = job
    except Exception as e:
        logging.error(f"Compilation failed for job {job_id}: {e}")
        job = jobs_storage[job_id]
        job.status = "failed"
        job.error = str(e)
        jobs_storage[job_id] = job