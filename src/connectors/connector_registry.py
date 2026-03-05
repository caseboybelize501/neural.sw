from typing import Dict, List
from abc import ABC, abstractmethod

# Base connector class

class BaseConnector(ABC):
    name: str
    operations: Dict[str, Dict[str, Any]]
    
    @abstractmethod
    def execute(self, operation: str, params: Dict[str, Any], secrets: Dict[str, str]) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def mock_response(self, operation: str) -> Dict[str, Any]:
        pass

# Connector registry

class ConnectorRegistry:
    def __init__(self):
        self.connectors = []
        
    def register(self, connector: BaseConnector) -> None:
        self.connectors.append(connector)
        
    def get_connector(self, name: str) -> BaseConnector:
        for connector in self.connectors:
            if connector.name == name:
                return connector
        return None
    
    def list_connectors(self) -> List[str]:
        return [c.name for c in self.connectors]

# Global registry instance
connector_registry = ConnectorRegistry()

# Example connector implementations

class StripeConnector(BaseConnector):
    name = "stripe"
    operations = {
        "fetch_revenue": {
            "params": ["date", "currency"],
            "output_schema": {"revenue": "number", "currency": "string"}
        }
    }
    
    def execute(self, operation: str, params: Dict[str, Any], secrets: Dict[str, str]) -> Dict[str, Any]:
        # Mock implementation
        return {"revenue": 1000, "currency": "USD"}
        
    def mock_response(self, operation: str) -> Dict[str, Any]:
        if operation == "fetch_revenue":
            return {"revenue": 1000, "currency": "USD"}
        return {}

# Register connectors
connector_registry.register(StripeConnector())