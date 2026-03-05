from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime

# Data models for the compiler system

class WorkflowSpec(BaseModel):
    text: str
    
    class Config:
        schema_extra = {
            "example": {
                "text": "Every morning at 7am pull our Stripe revenue from yesterday, compare it against the same day last week, if it dropped more than 15% send a Slack alert to #finance and create a high-priority Jira ticket with the analysis attached, otherwise log it to our dashboard."
            }
        }


class CompilationJob(BaseModel):
    id: str
    status: str  # started | compiled | deployed | failed
    spec: WorkflowSpec
    ir: Optional[Dict[str, Any]] = None
    generated_code: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime = datetime.now()
    
    class Config:
        schema_extra = {
            "example": {
                "id": "job_123",
                "status": "started",
                "spec": {
                    "text": "Every morning at 7am pull our Stripe revenue from yesterday, compare it against the same day last week, if it dropped more than 15% send a Slack alert to #finance and create a high-priority Jira ticket with the analysis attached, otherwise log it to our dashboard."
                }
            }
        }


class WorkflowIR(BaseModel):
    workflow_id: str
    version: str
    trigger: Dict[str, Any]
    steps: List[Dict[str, Any]]
    required_secrets: List[str]
    required_infra: List[Dict[str, Any]]
    estimated_cost_usd_month: float
    
    class Config:
        schema_extra = {
            "example": {
                "workflow_id": "workflow_123",
                "version": "1.0",
                "trigger": {"type": "schedule", "cron_expr": "0 7 * * *"},
                "steps": [],
                "required_secrets": [],
                "required_infra": [],
                "estimated_cost_usd_month": 50.0
            }
        }


class Deployment(BaseModel):
    workflow_id: str
    terraform_plan: str
    status: str  # pending | deploying | deployed | failed
    created_at: datetime = datetime.now()
    
    class Config:
        schema_extra = {
            "example": {
                "workflow_id": "workflow_123",
                "terraform_plan": "# Terraform code here",
                "status": "deployed"
            }
        }


class Execution(BaseModel):
    workflow_id: str
    execution_id: str
    status: str  # running | completed | failed
    started_at: datetime
    ended_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    
    class Config:
        schema_extra = {
            "example": {
                "workflow_id": "workflow_123",
                "execution_id": "exec_456",
                "status": "completed",
                "started_at": "2023-01-01T00:00:00Z",
                "result": {"revenue": 1000}
            }
        }