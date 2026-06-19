"""
Chat History Database Module
Saves and retrieves chat history using SQLite
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Any, Optional

DB_PATH = "chat_history.db"


def init_db():
    """Create the database table if it doesn't exist"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create table with name column
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            messages TEXT NOT NULL,
            name TEXT DEFAULT NULL
        )
    ''')
    
    # Add name column if it doesn't exist (for existing databases)
    try:
        cursor.execute("ALTER TABLE chat_sessions ADD COLUMN name TEXT DEFAULT NULL")
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    conn.commit()
    conn.close()


def save_chat(messages: List[Dict[str, Any]], name: str = None) -> int:
    """
    Save chat messages to database
    
    Args:
        messages: List of message dicts with 'role' and 'content'
        name: Optional name for the chat
    
    Returns:
        ID of the saved session
    """
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    messages_json = json.dumps(messages)
    timestamp = datetime.now().isoformat()
    
    cursor.execute(
        "INSERT INTO chat_sessions (timestamp, messages, name) VALUES (?, ?, ?)",
        (timestamp, messages_json, name)
    )
    
    session_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return session_id


def get_all_chats() -> List[Dict[str, Any]]:
    """
    Get all saved chat sessions
    
    Returns:
        List of chat sessions with id, timestamp, messages, and name
    """
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT id, timestamp, messages, name FROM chat_sessions ORDER BY timestamp DESC"
    )
    rows = cursor.fetchall()
    conn.close()
    
    chats = []
    for row in rows:
        chats.append({
            "id": row[0],
            "timestamp": row[1],
            "messages": json.loads(row[2]),
            "name": row[3]
        })
    
    return chats


def delete_chat(session_id: int) -> bool:
    """
    Delete a chat session by ID
    
    Args:
        session_id: ID of the chat to delete
    
    Returns:
        True if deleted, False if not found
    """
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM chat_sessions WHERE id = ?", (session_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


def delete_all_chats() -> bool:
    """Delete all chat sessions"""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM chat_sessions")
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


def get_chat_by_id(session_id: int) -> Optional[Dict[str, Any]]:
    """
    Get a specific chat session by ID
    
    Args:
        session_id: ID of the chat to retrieve
    
    Returns:
        Chat session dict or None if not found
    """
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT id, timestamp, messages FROM chat_sessions WHERE id = ?",
        (session_id,)
    )
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            "id": row[0],
            "timestamp": row[1],
            "messages": json.loads(row[2])
        }
    return None

def rename_chat(session_id: int, new_name: str) -> bool:
    """
    Rename a chat session by ID
    
    Args:
        session_id: ID of the chat to rename
        new_name: New name for the chat
    
    Returns:
        True if renamed, False if not found
    """
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute(
        "UPDATE chat_sessions SET name = ? WHERE id = ?",
        (new_name, session_id)
    )
    conn.commit()
    renamed = cursor.rowcount > 0
    conn.close()
    return renamed


def get_chat_name(session_id: int) -> Optional[str]:
    """
    Get the name of a chat session
    
    Args:
        session_id: ID of the chat
    
    Returns:
        Name of the chat or None if not found
    """
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT name FROM chat_sessions WHERE id = ?",
        (session_id,)
    )
    row = cursor.fetchone()
    conn.close()
    
    return row[0] if row else None