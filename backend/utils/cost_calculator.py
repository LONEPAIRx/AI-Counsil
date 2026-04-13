"""
AI Council — Cost Calculator
Calculates token cost per model per request.
"""

from utils.config import MODEL_PRICING


def calculate_cost(model_name: str, input_tokens: int, output_tokens: int) -> float:
    """Calculate the cost of a model call in USD.
    
    Args:
        model_name: One of 'gpt4', 'gemini', 'ollama'
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens
    
    Returns:
        Cost in USD (float)
    """
    pricing = MODEL_PRICING.get(model_name, {"input": 0, "output": 0})
    cost = (input_tokens * pricing["input"] / 1_000_000) + \
           (output_tokens * pricing["output"] / 1_000_000)
    return round(cost, 6)


def format_cost(cost_usd: float) -> str:
    """Format cost as a human-readable string."""
    if cost_usd == 0:
        return "Free"
    elif cost_usd < 0.01:
        return f"${cost_usd:.4f}"
    else:
        return f"${cost_usd:.2f}"
