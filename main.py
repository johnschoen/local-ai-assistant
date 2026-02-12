"""
Main Streamlit application - Local AI Assistant
"""

import streamlit as st
import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
from src.llm_interface import get_llm
from src.chat_manager import ChatManager
from src.rag_pipeline import RAGPipeline
from src.utils import ensure_dirs_exist

# Initialize directories
ensure_dirs_exist()

# Page configuration
st.set_page_config(
    page_title=config.PAGE_TITLE,
    page_icon=config.PAGE_ICON,
    layout="wide"
)

# Initialize session state
if "chat_manager" not in st.session_state:
    st.session_state.chat_manager = ChatManager()
    st.session_state.chat_manager.new_session()

if "llm" not in st.session_state:
    st.session_state.llm = get_llm()

if "rag_pipeline" not in st.session_state:
    st.session_state.rag_pipeline = RAGPipeline()

if "selected_model" not in st.session_state:
    st.session_state.selected_model = config.DEFAULT_MODEL

if "use_rag" not in st.session_state:
    st.session_state.use_rag = True

# ============================================================================
# SIDEBAR
# ============================================================================
with st.sidebar:
    st.title("⚙️ Settings")
    
    # Ollama health check
    llm_health = st.session_state.llm.health_check()
    if llm_health:
        st.success("✅ Ollama Connected")
    else:
        st.error("❌ Ollama Not Running")
        st.info("Start Ollama with: `ollama serve`")
    
    # Model selector
    st.subheader("Model Selection")
    available_models = st.session_state.llm.get_available_models()
    
    if available_models:
        selected_model = st.selectbox(
            "Choose Model:",
            available_models,
            index=available_models.index(st.session_state.selected_model) 
                if st.session_state.selected_model in available_models else 0
        )
        
        if selected_model != st.session_state.selected_model:
            st.session_state.selected_model = selected_model
            st.session_state.llm.set_model(selected_model)
            st.success(f"Model switched to: {selected_model}")
        
        # Show model description
        if selected_model in config.MODEL_DESCRIPTIONS:
            st.caption(f"📝 {config.MODEL_DESCRIPTIONS[selected_model]}")
    else:
        st.warning("No models available. Run `ollama pull llama3.1` first.")
    
    st.divider()
    
    # RAG toggle
    st.subheader("Knowledge Base")
    st.session_state.use_rag = st.checkbox(
        "Use Document Knowledge Base (RAG)",
        value=st.session_state.use_rag
    )
    
    # Document upload
    if st.session_state.use_rag:
        st.subheader("Upload Documents")
        uploaded_file = st.file_uploader(
            "Choose a file (PDF or TXT)",
            type=["pdf", "txt"]
        )
        
        if uploaded_file is not None:
            file_path = os.path.join(config.UPLOAD_FOLDER, uploaded_file.name)
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            with st.spinner(f"Ingesting {uploaded_file.name}..."):
                success = st.session_state.rag_pipeline.ingest_document(file_path)
            
            if success:
                st.success(f"✅ {uploaded_file.name} added to knowledge base")
            else:
                st.error(f"❌ Failed to ingest {uploaded_file.name}")
    
    st.divider()
    
    # Session management
    st.subheader("Session")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🆕 New Session"):
            st.session_state.chat_manager.new_session(st.session_state.selected_model)
            st.rerun()
    
    with col2:
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_manager.clear_current_session()
            st.rerun()
    
    st.divider()
    
    # Recent sessions
    st.subheader("Recent Sessions")
    sessions = st.session_state.chat_manager.list_sessions(5)
    for session in sessions:
        session_time = session['created_at'].split('T')[0]
        model = session['model_used'] or "Unknown"
        if st.button(f"📋 {session_time}", key=session['session_id']):
            history = st.session_state.chat_manager.get_session_history(session['session_id'])
            st.session_state.chat_manager.conversation_history = history
            st.session_state.chat_manager.session_id = session['session_id']
            st.rerun()

# ============================================================================
# MAIN CHAT AREA
# ============================================================================
st.title(f"{config.PAGE_ICON} {config.PAGE_TITLE}")

# Display conversation history
chat_container = st.container()
with chat_container:
    for msg in st.session_state.chat_manager.conversation_history:
        with st.chat_message(msg.role):
            st.markdown(msg.content)

# Chat input
col1, col2 = st.columns([0.9, 0.1])

with col1:
    user_input = st.chat_input("Type your message...", key="user_input")

with col2:
    send_button = st.button("Send", key="send_btn")

# Process chat
if user_input or send_button:
    if user_input:
        # Add user message
        st.session_state.chat_manager.add_message("user", user_input)
        
        # Get RAG context if enabled
        rag_context = ""
        if st.session_state.use_rag:
            rag_context = st.session_state.rag_pipeline.get_context(user_input)
        
        # Build prompt
        if rag_context:
            prompt = f"""Based on the following context, answer the user's question.

Context:
{rag_context}

User: {user_input}"""
        else:
            prompt = user_input
        
        # Generate response
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            
            try:
                response_generator = st.session_state.llm.generate(
                    prompt=prompt,
                    temperature=0.7,
                    stream=True
                )
                
                for chunk in response_generator:
                    full_response += chunk
                    message_placeholder.markdown(full_response + "▌")
                
                message_placeholder.markdown(full_response)
            except Exception as e:
                message_placeholder.error(f"Error generating response: {str(e)}")
                full_response = f"Error: {str(e)}"
        
        # Save assistant response
        st.session_state.chat_manager.add_message("assistant", full_response)

# ============================================================================
# FOOTER
# ============================================================================
st.divider()
st.caption(f"Model: {st.session_state.selected_model} | Session: {st.session_state.chat_manager.session_id[:8]}...")
