import re
from typing import List, Dict, Any
from dataclasses import dataclass

@dataclass
class Token:
    type: str
    value: str
    confidence: float = 1.0
    alternatives_if_ambiguous: List[str] = None
    
    def __repr__(self):
        return f"Token(type='{self.type}', value='{self.value}')"

# Token types
TOKEN_TYPES = [
    ('TRIGGER', r'every|at|when|on'),
    ('ACTION', r'send|create|update|delete|log|notify'),
    ('CONDITION', r'if|else|unless|compare|check'),
    ('DATA_SOURCE', r'pull|fetch|get|read|query'),
    ('OUTPUT', r'slack|email|jira|dashboard|alert'),
    ('TIME_UNIT', r'minute|hour|day|week|month'),
    ('NUMBER', r'\d+(?:\.\d+)?'),
    ('OPERATOR', r'>=|<=|>|<|==|!=|and|or'),
    ('CONNECTOR', r'stripe|slack|jira|airtable|google_sheets|webhook'),
    ('PUNCTUATION', r'[.,;:()\[\]{}])
]

# Precompiled regex patterns
TOKEN_PATTERNS = [(name, re.compile(pattern)) for name, pattern in TOKEN_TYPES]

def tokenize(text: str) -> List[Token]:
    tokens = []
    pos = 0
    
    while pos < len(text):
        match = None
        for token_type, regex in TOKEN_PATTERNS:
            current_match = regex.match(text, pos)
            if current_match:
                value = current_match.group(0)
                tokens.append(Token(type=token_type, value=value))
                pos = current_match.end()
                match = True
                break
        
        if not match:
            pos += 1
    
    return tokens

# Example usage
if __name__ == "__main__":
    spec = "Every morning at 7am pull our Stripe revenue from yesterday, compare it against the same day last week, if it dropped more than 15% send a Slack alert to #finance and create a high-priority Jira ticket with the analysis attached, otherwise log it to our dashboard."
    tokens = tokenize(spec)
    print(tokens)