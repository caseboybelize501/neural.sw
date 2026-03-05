from typing import List, Dict, Any
from src.compiler.ir_builder import WorkflowIR
from src.connectors.connector_registry import connector_registry

def analyze_semantics(ir: WorkflowIR) -> None:
    """
    Perform semantic analysis on the workflow IR.
    - Resolve integrations
    - Validate data types
    - Flag ambiguity
    """
    
    # Check if all required connectors are available
    required_connectors = set()
    for step in ir.steps:
        if 'connector' in step:
            required_connectors.add(step['connector'])
    
    missing_connectors = []
    for connector_name in required_connectors:
        if not connector_registry.get_connector(connector_name):
            missing_connectors.append(connector_name)
    
    if missing_connectors:
        raise ValueError(f"Missing connectors: {missing_connectors}")
    
    # Validate data types and schemas
    for step in ir.steps:
        validate_step_schema(step)
    
    # Resolve dependencies
    resolve_dependencies(ir)
    
    print("Semantic analysis completed successfully")

def validate_step_schema(step: Dict[str, Any]) -> None:
    """
    Validate that the step's schema is correct.
    """
    # Placeholder for actual validation logic
    pass

def resolve_dependencies(ir: WorkflowIR) -> None:
    """
    Resolve dependencies between steps.
    """
    # Placeholder for dependency resolution logic
    pass

# Example usage
if __name__ == "__main__":
    from src.compiler.ir_builder import build_ir
    from src.compiler.parser import parse
    from src.compiler.lexer import tokenize
    
    spec = "Every morning at 7am pull our Stripe revenue from yesterday, compare it against the same day last week, if it dropped more than 15% send a Slack alert to #finance and create a high-priority Jira ticket with the analysis attached, otherwise log it to our dashboard."
    tokens = tokenize(spec)
    ast = parse(tokens)
    ir = build_ir(ast)
    analyze_semantics(ir)