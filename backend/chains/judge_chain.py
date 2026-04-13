"""
AI Council — AI Judge Chain
Uses GPT-4o-mini to evaluate and score responses from all 3 models.
"""

import json
from langchain_core.messages import HumanMessage
from models.openai_model import get_openai_judge_model, is_openai_configured
from chains.prompt_templates import JUDGE_PROMPT


async def judge_responses(question: str, gpt4_response: str,
                          gemini_response: str, ollama_response: str) -> dict:
    """Have GPT-4o-mini judge all 3 model responses.
    
    Args:
        question: The original question
        gpt4_response: GPT-4's response text
        gemini_response: Gemini's response text
        ollama_response: Ollama's response text
    
    Returns:
        Dict with scores, winner, and summary
    """
    if not is_openai_configured():
        return {
            "error": "OpenAI API key required for AI Judge feature",
            "scores": {},
            "winner": None,
            "summary": "Judge unavailable — no OpenAI API key configured.",
        }
    
    try:
        judge = get_openai_judge_model()
        
        formatted_prompt = JUDGE_PROMPT.format(
            question=question,
            response_a=gpt4_response or "(No response — model was disabled or errored)",
            response_b=gemini_response or "(No response — model was disabled or errored)",
            response_c=ollama_response or "(No response — model was disabled or errored)",
        )
        
        result = await judge.ainvoke([HumanMessage(content=formatted_prompt)])
        
        # Parse the JSON response
        try:
            # Try to extract JSON from the response
            content = result.content.strip()
            # Handle case where model wraps in markdown code blocks
            if content.startswith("```"):
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
                content = content.strip()
            
            judge_result = json.loads(content)
            return judge_result
        except json.JSONDecodeError:
            return {
                "error": "Judge returned invalid JSON",
                "raw_response": result.content,
                "scores": {},
                "winner": None,
                "summary": "Could not parse judge response.",
            }
    
    except Exception as e:
        return {
            "error": str(e),
            "scores": {},
            "winner": None,
            "summary": f"Judge failed: {str(e)}",
        }
