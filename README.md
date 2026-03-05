# Neural.sw - Neural Workflow Compiler

**Write what you want to happen in plain English. The compiler turns it into running infrastructure.**

By 2028, the dominant programming paradigm is shifting from writing code to specifying intent. Not prompt engineering — actual compilation: the system takes a natural language workflow specification, parses it into an abstract workflow graph, resolves dependencies, selects the optimal execution strategy (agent chain, parallel workers, event stream, scheduled batch), generates all backend code, provisions infrastructure via Terraform, deploys it, and monitors it — all from a single English description.

## System Architecture


Natural Language Spec
↓
[Lexer] → tokens (triggers, actions, conditions, data_sources, outputs)
↓
[Parser] → Abstract Syntax Tree (WorkflowAST)
↓
[IR Builder] → Workflow IR (normalized execution graph)
↓
[Semantic Analyzer] → resolve integrations, validate data types, flag ambiguity
↓
[Optimizer] → parallelization opportunities, redundant step removal
↓
[Code Generator] → Python/Temporal workflow + activity functions
↓
[Infra Generator] → Terraform (cloud resources, secrets, scheduler)
↓
[Sandbox Validator] → dry-run with mock data, verify outputs
↓ (if fail → error → LLaMA repair loop → back to Code Generator)
[Deployment Engine] → apply Terraform, register Temporal workflow
↓
[Runtime Monitor] → execution history, alerting, drift detection


## Stack

- **Frontend**: Next.js (spec editor + IR visualizer + deployment dashboard)
- **Compiler core**: Python (pipeline stages, AST, IR)
- **Workflow runtime**: Temporal (durable workflow execution)
- **AI: Parsing**: LLaMA.cpp via http://llama:8000/generate
- **AI: Repair**: LLaMA.cpp (code repair on validation failure)
- **Infra**: Terraform CLI (wrapped via subprocess)
- **Database**: PostgreSQL (specs, compiled workflows, execution history)
- **Sandbox**: Docker (isolated dry-run environment)
- **Queue**: Celery + Redis (async compilation jobs)
- **Integration bus**: pluggable connector registry (Stripe, Slack, Jira, etc.)

## Features

1. Natural language workflow specification
2. Multi-stage compiler pipeline
3. Integration with cloud infrastructure via Terraform
4. Execution monitoring and alerting
5. Sandboxed validation before deployment
6. AI-powered ambiguity resolution

## Quick Start

bash
# Install dependencies
pip install -r requirements.txt

# Run the application
uvicorn src.main:app --reload


## API Endpoints

- `POST /api/compile` → { spec_text } → { job_id }
- `GET  /api/compile/:job_id` → compilation status + IR + generated code
- `POST /api/compile/:id/confirm` → approve plain-English summary → trigger deploy
- `GET  /api/workflows` → deployed workflows list
- `GET  /api/workflows/:id/runs` → execution history
- `POST /api/workflows/:id/pause` → pause Temporal workflow
- `GET  /api/connectors` → available connector list
- `POST /api/connectors/register` → third-party connector registration
- `GET  /health` → { status, temporal_connected, queue_depth }
