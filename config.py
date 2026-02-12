"""
Configuration management for local AI assistant
Supports multiple machine profiles (RTX 4070, RTX 5080, etc.)
"""

import os
from enum import Enum

class MachineProfile(Enum):
    RTX_4070 = "4070"
    RTX_5080 = "5080"

# Auto-detect or override
MACHINE = os.getenv("MACHINE_PROFILE", "4070")

# ============================================================================
# OLLAMA CONFIGURATION
# ============================================================================
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_TIMEOUT = 120  # seconds

# ============================================================================
# MODEL CONFIGURATIONS BY MACHINE
# ============================================================================

if MACHINE == "4070":
    # RTX 4070 (8GB VRAM) - Conservative settings
    RECOMMENDED_MODELS = {
        "q_and_a": "llama3.1:latest",
        "coding": "llama3.1:latest",
        "creative": "llama3.1:latest",
        "balanced": "llama3.1:latest"
    }
    DEFAULT_MODEL = "llama3.1:latest"
    CONTEXT_WINDOW = 4096
    BATCH_SIZE = 1
    NUM_GPU_LAYERS = 30
    
else:  # RTX 5080
    # RTX 5080 (16GB VRAM) - Aggressive settings
    RECOMMENDED_MODELS = {
        "q_and_a": "llama3.1:latest",
        "coding": "llama3.1:latest",
        "creative": "llama3.1:latest",
        "balanced": "llama3.1:latest"
    }
    DEFAULT_MODEL = "llama3.1:latest"
    CONTEXT_WINDOW = 8192
    BATCH_SIZE = 2
    NUM_GPU_LAYERS = 50

# ============================================================================
# EMBEDDING & RAG CONFIGURATION
# ============================================================================
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # Local, lightweight embedding model
CHROMA_DB_PATH = "data/vectorstore"
UPLOAD_FOLDER = "data/uploads"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
TOP_K_RESULTS = 3  # Number of RAG results to include

# ============================================================================
# CHAT CONFIGURATION
# ============================================================================
DATABASE_PATH = "data/chat_history.db"
MAX_CONVERSATION_HISTORY = 15  # Number of messages to keep in context
SESSION_TIMEOUT = 3600  # seconds (1 hour)

# ============================================================================
# UI CONFIGURATION
# ============================================================================
PAGE_TITLE = "Local AI Assistant"
PAGE_ICON = "🤖"
SIDEBAR_WIDTH = 300

# ============================================================================
# MODEL DESCRIPTION
# ============================================================================
MODEL_DESCRIPTIONS = {
    "llama3.1:latest": "Advanced reasoning, coding, creative writing - best all-arounder",
    "llama3:latest": "Good baseline model",
    "llama3.2:1b": "Fast but limited capability",
}
