from typing import Dict, Any
from src.compiler.ir_builder import WorkflowIR

# Temporal code generation

def generate_temporal_code(ir: WorkflowIR) -> str:
    """
    Generate Python/Temporal workflow code from the IR.
    """
    
    # Start with imports and basic structure
    code = '''import asyncio
from temporalio import activity, workflow
from temporalio.client import Client
from temporalio.worker import Worker

@activity.defn(name="fetch_stripe_data")
async def fetch_stripe_data() -> dict:
    # Implementation here
    return {"revenue": 1000}

@activity.defn(name="compare_revenue")
async def compare_revenue(prev_revenue: float, current_revenue: float) -> bool:
    # Implementation here
    return True

@workflow.defn(name="revenue_workflow")
class RevenueWorkflow:
    @workflow.run
    async def run(self) -> None:
        # Workflow logic here
        pass
'''
    
    # Add steps based on IR
    for step in ir.steps:
        code += generate_step_code(step)
    
    return code

def generate_step_code(step: Dict[str, Any]) -> str:
    """
    Generate code for a single step.
    """
    # Placeholder for actual code generation logic
    if step['step_type'] == 'activity':
        return f"# Activity step: {step.get('operation', 'unknown')}
"
    elif step['step_type'] == 'decision':
        return f"# Decision step based on {step.get('condition', 'unknown')}
"
    else:
        return "# Unknown step type
"

# Example usage
if __name__ == "__main__":
    from src.compiler.ir_builder import build_ir
    from src.compiler.parser import parse
    from src.compiler.lexer import tokenize
    
    spec = "Every morning at 7am pull our Stripe revenue from yesterday, compare it against the same day last week, if it dropped more than 15% send a Slack alert to #finance and create a high-priority Jira ticket with the analysis attached, otherwise log it to our dashboard."
    tokens = tokenize(spec)
    ast = parse(tokens)
    ir = build_ir(ast)
    code = generate_temporal_code(ir)
    print(code)