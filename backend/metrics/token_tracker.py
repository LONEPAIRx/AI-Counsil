"""
AI Council — Token Tracker
Tracks tokens consumed, timing, and cost for each model response.
"""

import time
import tiktoken
from utils.config import MODEL_PRICING


class TokenTracker:
    """Tracks performance metrics for a single model invocation."""
    
    def __init__(self, model_name: str):
        self.model_name = model_name
        self.start_time = None
        self.end_time = None
        self.first_token_time = None
        self.input_tokens = 0
        self.output_tokens = 0
        self.error = False
    
    def start(self):
        """Mark the start of model invocation."""
        self.start_time = time.time()
    
    def mark_first_token(self):
        """Mark when the first token arrives (for streaming)."""
        if self.first_token_time is None:
            self.first_token_time = time.time()
    
    def stop(self, input_text: str = "", output_text: str = "", response_metadata: dict = None):
        """Mark invocation complete and calculate token counts."""
        self.end_time = time.time()
        
        # Try to get token counts from response metadata first
        if response_metadata:
            usage = response_metadata.get("token_usage") or response_metadata.get("usage", {})
            if usage:
                self.input_tokens = usage.get("prompt_tokens", 0) or usage.get("input_tokens", 0)
                self.output_tokens = usage.get("completion_tokens", 0) or usage.get("output_tokens", 0)
        
        # Fallback: estimate with tiktoken for OpenAI, or character-based for others
        if self.input_tokens == 0 and input_text:
            self.input_tokens = self._estimate_tokens(input_text)
        if self.output_tokens == 0 and output_text:
            self.output_tokens = self._estimate_tokens(output_text)
    
    def stop_with_error(self):
        """Mark invocation as failed."""
        self.end_time = time.time()
        self.error = True
    
    def _estimate_tokens(self, text: str) -> int:
        """Estimate token count. Uses tiktoken for accuracy, falls back to word-based."""
        try:
            enc = tiktoken.encoding_for_model("gpt-4o")
            return len(enc.encode(text))
        except Exception:
            # Rough estimate: ~4 characters per token
            return len(text) // 4
    
    def get_metrics(self) -> dict:
        """Return all collected metrics as a dict."""
        total_time = (self.end_time - self.start_time) if (self.start_time and self.end_time) else 0
        ttft = (self.first_token_time - self.start_time) if (self.start_time and self.first_token_time) else None
        total_tokens = self.input_tokens + self.output_tokens
        tps = self.output_tokens / total_time if total_time > 0 else 0
        
        # Calculate cost
        pricing = MODEL_PRICING.get(self.model_name, {"input": 0, "output": 0})
        cost = (self.input_tokens * pricing["input"] / 1_000_000) + \
               (self.output_tokens * pricing["output"] / 1_000_000)
        
        return {
            "model": self.model_name,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": total_tokens,
            "time_to_first_token_ms": round(ttft * 1000) if ttft else None,
            "total_response_time_seconds": round(total_time, 2),
            "tokens_per_second": round(tps, 1),
            "estimated_cost_usd": round(cost, 6),
            "error": self.error,
        }
