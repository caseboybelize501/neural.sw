from typing import Dict, Any
from src.connectors.connector_registry import BaseConnector

# Stripe connector implementation

class StripeConnector(BaseConnector):
    name = "stripe"
    operations = {
        "fetch_revenue": {
            "params": ["date", "currency"],
            "output_schema": {"revenue": "number", "currency": "string"}
        },
        "compare_revenue": {
            "params": ["prev_revenue", "current_revenue"],
            "output_schema": {"is_dropped": "boolean", "percentage_change": "number"}
        }
    }
    
    def execute(self, operation: str, params: Dict[str, Any], secrets: Dict[str, str]) -> Dict[str, Any]:
        # In a real implementation, this would make actual API calls to Stripe
        if operation == "fetch_revenue":
            return {
                "revenue": 1000,
                "currency": params.get("currency", "USD")
            }
        elif operation == "compare_revenue":
            # Mock comparison logic
            prev = params.get("prev_revenue", 0)
            current = params.get("current_revenue", 0)
            change = ((current - prev) / prev) * 100 if prev != 0 else 0
            return {
                "is_dropped": change < -15,
                "percentage_change": change
            }
        return {}
        
    def mock_response(self, operation: str) -> Dict[str, Any]:
        # Return mock responses for sandbox validation
        if operation == "fetch_revenue":
            return {
                "revenue": 1000,
                "currency": "USD"
            }
        elif operation == "compare_revenue":
            return {
                "is_dropped": False,
                "percentage_change": -5
            }
        return {}

# Register the connector
from src.connectors.connector_registry import connector_registry
connector_registry.register(StripeConnector())