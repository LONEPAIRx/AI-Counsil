"""
AI Council — LangChain Prompt Templates
All prompt templates used across the application.
"""

from langchain_core.prompts import PromptTemplate


# --- Battle Mode Prompt (sent to all 3 models) ---
BATTLE_PROMPT = PromptTemplate(
    input_variables=["chat_history", "question"],
    template="""You are a helpful, accurate, and concise assistant.

Previous conversation:
{chat_history}

User question: {question}

Provide a clear, well-structured answer."""
)


# --- RAG Prompt (Document Mode) ---
RAG_PROMPT = PromptTemplate(
    input_variables=["context", "chat_history", "question"],
    template="""Answer the question using ONLY the provided document context below.
If the answer is not in the context, say "This information is not in the provided documents."

Document context:
{context}

Previous conversation:
{chat_history}

Question: {question}

Answer (cite which document/section you used):"""
)


# --- AI Judge Prompt ---
JUDGE_PROMPT = PromptTemplate(
    input_variables=["question", "response_a", "response_b", "response_c"],
    template="""You are an impartial judge evaluating three AI responses to the same question.

Question: {question}

Response A (GPT-4): {response_a}
Response B (Gemini): {response_b}
Response C (Local Ollama): {response_c}

Score each response from 1-10 on: accuracy, clarity, completeness, and conciseness.
Return ONLY valid JSON in this exact format:
{{"scores": {{"gpt4": {{"score": X, "reason": "..."}}, "gemini": {{"score": X, "reason": "..."}}, "ollama": {{"score": X, "reason": "..."}}}}, "winner": "model_name", "summary": "..."}}"""
)


# --- Pre-built Prompt Templates for Users ---
USER_TEMPLATES = {
    "code_review": {
        "name": "Code Review",
        "icon": "🔍",
        "description": "Get a thorough code review with suggestions",
        "template": "Review the following code for bugs, performance issues, and best practices. Suggest improvements:\n\n{input}",
    },
    "eli5": {
        "name": "Explain Like I'm 5",
        "icon": "👶",
        "description": "Get a simple explanation of a complex topic",
        "template": "Explain the following concept in very simple terms, as if explaining to a 5-year-old:\n\n{input}",
    },
    "debug": {
        "name": "Debug This",
        "icon": "🐛",
        "description": "Find and fix bugs in your code",
        "template": "Find the bugs in this code, explain what's wrong, and provide the corrected version:\n\n{input}",
    },
    "summarize": {
        "name": "Summarize",
        "icon": "📝",
        "description": "Get a concise summary of any text",
        "template": "Provide a concise, well-structured summary of the following text. Include key points and takeaways:\n\n{input}",
    },
    "translate": {
        "name": "Translate",
        "icon": "🌐",
        "description": "Translate text between languages",
        "template": "Translate the following text to English (or if already in English, translate to Spanish). Preserve tone and meaning:\n\n{input}",
    },
    "essay_writing": {
        "name": "Essay Writing",
        "icon": "✍️",
        "description": "Get help writing an essay or article",
        "template": "Write a well-structured essay or article on the following topic. Include an introduction, body paragraphs with evidence/examples, and a conclusion:\n\n{input}",
    },
}
