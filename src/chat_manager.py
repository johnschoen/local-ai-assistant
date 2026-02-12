"""
Chat Manager - Handles conversation history, context, and session management
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

class Message:
    def __init__(self, role: str, content: str, timestamp: str = None):
        self.role = role  # "user" or "assistant"
        self.content = content
        self.timestamp = timestamp or datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp
        }

class ChatManager:
    def __init__(self, db_path: str = config.DATABASE_PATH):
        self.db_path = db_path
        self.init_db()
        self.session_id = None
        self.conversation_history = []
    
    def init_db(self):
        """Initialize SQLite database"""
        os.makedirs(os.path.dirname(self.db_path) or ".", exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Sessions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                created_at TEXT,
                updated_at TEXT,
                model_used TEXT,
                notes TEXT
            )
        """)
        
        # Messages table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                role TEXT,
                content TEXT,
                timestamp TEXT,
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
            )
        """)
        
        # Handoff notes table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS handoff_notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                notes TEXT,
                created_at TEXT,
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def new_session(self, model: str = None) -> str:
        """Start a new chat session"""
        import uuid
        self.session_id = str(uuid.uuid4())
        self.conversation_history = []
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO sessions (session_id, created_at, updated_at, model_used)
            VALUES (?, ?, ?, ?)
        """, (self.session_id, datetime.now().isoformat(), datetime.now().isoformat(), model))
        conn.commit()
        conn.close()
        
        return self.session_id
    
    def add_message(self, role: str, content: str) -> Message:
        """Add message to current session"""
        if not self.session_id:
            self.new_session()
        
        msg = Message(role, content)
        self.conversation_history.append(msg)
        
        # Save to database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO messages (session_id, role, content, timestamp)
            VALUES (?, ?, ?, ?)
        """, (self.session_id, role, content, msg.timestamp))
        conn.commit()
        conn.close()
        
        return msg
    
    def get_context(self, max_messages: int = None) -> str:
        """Get formatted conversation context for LLM"""
        max_messages = max_messages or config.MAX_CONVERSATION_HISTORY
        
        # Get last N messages
        recent_messages = self.conversation_history[-max_messages:]
        
        context = "Conversation history:\n"
        for msg in recent_messages:
            context += f"{msg.role.upper()}: {msg.content}\n"
        
        return context
    
    def generate_handoff_notes(self, summary: str) -> str:
        """Save handoff notes for session transition"""
        if not self.session_id:
            return None
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO handoff_notes (session_id, notes, created_at)
            VALUES (?, ?, ?)
        """, (self.session_id, summary, datetime.now().isoformat()))
        conn.commit()
        conn.close()
        
        return summary
    
    def get_handoff_notes(self, session_id: str) -> str:
        """Retrieve handoff notes from a previous session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT notes FROM handoff_notes
            WHERE session_id = ? ORDER BY created_at DESC LIMIT 1
        """, (session_id,))
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else None
    
    def get_session_history(self, session_id: str) -> List[Dict]:
        """Retrieve all messages from a session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT role, content, timestamp FROM messages
            WHERE session_id = ? ORDER BY id ASC
        """, (session_id,))
        results = cursor.fetchall()
        conn.close()
        
        return [
            {
                "role": row[0],
                "content": row[1],
                "timestamp": row[2]
            }
            for row in results
        ]
    
    def list_sessions(self, limit: int = 10) -> List[Dict]:
        """List recent sessions"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT session_id, created_at, model_used
            FROM sessions ORDER BY updated_at DESC LIMIT ?
        """, (limit,))
        results = cursor.fetchall()
        conn.close()
        
        return [
            {
                "session_id": row[0],
                "created_at": row[1],
                "model_used": row[2]
            }
            for row in results
        ]
    
    def clear_current_session(self):
        """Clear conversation history for current session"""
        self.conversation_history = []
