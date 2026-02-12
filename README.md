# Local AI Assistant - MVP

A fully offline, local AI chatbot built with Streamlit and Ollama. Features model selection, conversation history, RAG capabilities, and session management.

## Features

✅ **Model Selection** - Switch between Ollama models on the fly
✅ **Chat Interface** - Clean Streamlit UI with real-time streaming
✅ **Conversation History** - SQLite-backed persistent sessions
✅ **RAG Pipeline** - Ingest and query custom documents
✅ **Handoff Notes** - Generate context summaries between sessions
✅ **Multi-Machine Support** - Easy config switching between RTX 4070/5080

## Prerequisites

- **Ollama** installed and running
- **Python 3.10+**
- **Conda** (optional but recommended)

## Quick Start

### 1. Start Ollama (in separate terminal)
```bash
ollama serve
```

### 2. Pull a model
```bash
ollama pull llama3.1:latest
```

### 3. Setup environment
```bash
# Create conda environment
conda create -n local-ai-assistant python=3.10 -y
conda activate local-ai-assistant

# Install dependencies
pip install -r requirements.txt
```

### 4. Run the app
```bash
streamlit run main.py
```

The app will open at `http://localhost:8501`

## Project Structure

```
local-ai-assistant/
├── main.py                      # Streamlit entry point
├── config.py                    # Configuration (model, paths, etc)
├── requirements.txt             # Python dependencies
├── src/
│   ├── llm_interface.py         # Ollama integration
│   ├── chat_manager.py          # Conversation & session management
│   ├── rag_pipeline.py          # Document ingestion & retrieval
│   └── utils.py                 # Helper functions
├── data/
│   ├── uploads/                 # User-uploaded documents
│   ├── vectorstore/             # Chroma vector database
│   └── chat_history.db          # SQLite chat history
└── README.md
```

## Configuration

Edit `config.py` to:
- Change machine profile (4070 vs 5080)
- Adjust context window size
- Set embedding model
- Configure RAG parameters

### Switch Machine Profile
```bash
# For RTX 4070 (default)
set MACHINE_PROFILE=4070

# For RTX 5080
set MACHINE_PROFILE=5080
```

## Usage

1. **Select Model** - Choose from available Ollama models in sidebar
2. **Upload Documents** - Add PDFs or TXT files to knowledge base
3. **Chat** - Type questions and get streaming responses
4. **Sessions** - Create new sessions or load previous ones
5. **Handoff Notes** - Generate notes when switching contexts

## Roadmap (Future Phases)

- [ ] Phase 3: Enhanced RAG (web scraping, API integration)
- [ ] Phase 4: Structured handoff notes with templates
- [ ] Phase 5: Advanced features (multi-turn analysis, custom model fine-tuning)
- [ ] Integration with RTX 5080 beast machine

## Troubleshooting

**"Ollama Not Running"** - Start Ollama with `ollama serve`

**No models available** - Pull with `ollama pull llama3.1:latest`

**Out of memory errors** - Use smaller model or reduce context window in config.py

**Slow responses** - Check GPU allocation in Ollama settings

## Development Notes

- MVP built for RTX 4070 (8GB VRAM)
- Uses llama3.1 as default model
- Streaming responses for better UX
- SQLite for lightweight persistence
- Chroma for vector storage (optional)

## License

MIT
