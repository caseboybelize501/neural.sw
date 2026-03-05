from typing import Dict, Any
from src.compiler.ir_builder import WorkflowIR

# Terraform infrastructure generation

def generate_terraform(ir: WorkflowIR) -> str:
    """
    Generate Terraform HCL code from the IR.
    """
    
    terraform_code = '''# Generated Terraform for Neural.sw workflow

provider "aws" {
  region = "us-east-1"
}

# EventBridge rule for cron trigger
resource "aws_cloudwatch_event_rule" "workflow_schedule" {
  name                = "${var.workflow_id}-schedule"
  schedule_expression = "${var.cron_expr}"
}

# Lambda function to trigger workflow
resource "aws_lambda_function" "workflow_trigger" {
  filename         = "lambda.zip"
  function_name    = "${var.workflow_id}-trigger"
  role             = aws_iam_role.lambda_role.arn
  handler          = "index.handler"
  runtime          = "python3.9"
}

# IAM role for Lambda
resource "aws_iam_role" "lambda_role" {
  name = "${var.workflow_id}-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })
}

# Temporal worker ECS task
resource "aws_ecs_task_definition" "temporal_worker" {
  family                   = "${var.workflow_id}-worker"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = 256
  memory                   = 512
  task_role_arn            = aws_iam_role.ecs_task_role.arn
  execution_role_arn       = aws_iam_role.ecs_execution_role.arn

  container_definitions = jsonencode([
    {
      name  = "worker"
      image = "temporalio/auto-setup:latest"
      portMappings = [
        {
          containerPort = 7233
          hostPort      = 7233
        }
      ]
    }
  ])
}

# Secrets management
resource "aws_secretsmanager_secret" "workflow_secrets" {
  name = "${var.workflow_id}-secrets"
}

# CloudWatch alarms for monitoring
resource "aws_cloudwatch_metric_alarm" "workflow_failure" {
  alarm_name          = "${var.workflow_id}-failure"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "Errors"
  namespace           = "AWS/Events"
  period              = 300
  statistic           = "Sum"
  threshold           = 0
  alarm_description   = "Workflow failed"
  actions_enabled     = true
}
'''
    
    # Add specific resources based on IR requirements
    for infra_req in ir.required_infra:
        terraform_code += generate_infra_resource(infra_req)
    
    return terraform_code

def generate_infra_resource(req: Dict[str, Any]) -> str:
    """
    Generate Terraform resource code for a specific infrastructure requirement.
    """
    # Placeholder for actual resource generation logic
    return f"# Resource for {req.get('resource_type', 'unknown')}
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
    terraform_code = generate_terraform(ir)
    print(terraform_code)