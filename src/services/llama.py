import requests
import json
from typing import Dict, Any

# LLaMA service for natural language parsing and repair

class LLaMAService:
    def __init__(self, base_url: str = "http://llama:8000"):
        self.base_url = base_url
        
    def generate_response(self, prompt: str, temperature: float = 0.2, max_tokens: int = 1024) -> Dict[str, Any]:
        """
        Generate a response from LLaMA.
        """
        try:
            response = requests.post(
                f"{self.base_url}/generate",
                json={
                    "prompt": prompt,
                    "temperature": temperature,
                    "max_tokens": max_tokens
                }
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                raise Exception(f"LLaMA API error: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"Error calling LLaMA service: {e}")
            # Return mock response for development
            return {
                "text": f"Mock response to: {prompt[:50]}..."
            }
    
    def parse_workflow_spec(self, spec_text: str) -> Dict[str, Any]:
        """
        Parse workflow specification into structured tokens.
        """
        prompt = f"Parse this workflow specification into structured tokens.\nSpec: {spec_text}\nIdentify: triggers (when does this run?), data_sources (what data is read?), conditions (if/else logic), actions (what happens?), outputs (notifications/logs).\nReturn JSON: {{ \"tokens\": [{{ \"type\", \"value\", \"confidence\", \"alternatives_if_ambiguous\" }}, ...], \"ambiguities\": [{{ \"token_index\", \"question_for_clarification\" }}] }}"
        
        result = self.generate_response(prompt, temperature=0.2, max_tokens=1024)
        return json.loads(result.get("text", "{}"))
    
    def explain_workflow(self, ir: Dict[str, Any], connectors: List[str]) -> Dict[str, Any]:
        """
        Explain workflow to non-technical user in plain English.
        """
        prompt = f"Explain this workflow to a non-technical user in plain English.\nWorkflow IR: {json.dumps(ir)}\nAvailable connectors: {connectors}.\nReturn JSON: {{ \"plain_english_summary\": \"string (150 words)\", \"steps_explained\": [{{ \"step_id\", \"plain_description\" }}, ...], \"estimated_run_frequency\": \"string\", \"data_accessed\": [\"string\"], \"alerts_sent_to\": [\"string\"] }}"
        
        result = self.generate_response(prompt, temperature=0.5, max_tokens=512)
        return json.loads(result.get("text", "{}"))

# Global instance
llama_service = LLaMAService()

# Example usage
if __name__ == "__main__":
    spec = "Every morning at 7am pull our Stripe revenue from yesterday, compare it against the same day last week, if it dropped more than 15% send a Slack alert to #finance and create a high-priority Jira ticket with the analysis attached, otherwise log it to our dashboard."
    
    tokens = llama_service.parse_workflow_spec(spec)
    print("Parsed tokens:", tokens)