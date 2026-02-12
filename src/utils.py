"""
Utility functions for the local AI assistant
"""

import os
from pathlib import Path
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def ensure_dirs_exist():
    """Ensure all required directories exist"""
    Path(config.UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)
    Path(config.CHROMA_DB_PATH).mkdir(parents=True, exist_ok=True)
    Path(os.path.dirname(config.DATABASE_PATH)).mkdir(parents=True, exist_ok=True)

def format_prompt_with_context(user_input: str, rag_context: str = None) -> str:
    """
    Format user input with optional RAG context for the LLM
    """
    if rag_context:
        return f"""Based on the following context, answer the user's question.

Context:
{rag_context}

User: {user_input}"""
    else:
        return user_input