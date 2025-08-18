# db_manager.py
import sqlite3
import uuid
import os
from typing import List, Dict, Tuple, Optional

# Get the project root directory (two levels up from this file)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_NAME = os.path.join(PROJECT_ROOT, "app_data.db")

def init_db():
    """Initializes the database with the new schema."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        # Table for processed documents
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL UNIQUE,
                redis_index_name TEXT NOT NULL UNIQUE
            )
        """)
        # Table for individual chat sessions, linked to a document
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_uuid TEXT NOT NULL UNIQUE,
                document_id INTEGER NOT NULL,
                session_name TEXT NOT NULL, 
                FOREIGN KEY (document_id) REFERENCES documents (id)
            )
        """)
        # Table for chat messages, linked to a session
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES chat_sessions (id)
            )
        """)
        conn.commit()

# --- Document Management (No changes in this section) ---
def add_document_record(filename: str, redis_index_name: str):
    # ... (same as before) ...
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO documents (filename, redis_index_name) VALUES (?, ?)",
                (filename, redis_index_name)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            print(f"Record for {filename} already exists.")


def get_document_info(filename: str) -> Optional[Tuple[int, str]]:
    # ... (same as before) ...
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, redis_index_name FROM documents WHERE filename = ?", (filename,))
        result = cursor.fetchone()
        return result if result else None

# --- Session Management (Updated functions) ---
def create_new_session(document_id: int, session_name: str) -> str:
    """Creates a new chat session for a document and returns the session UUID."""
    session_uuid = str(uuid.uuid4())
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO chat_sessions (session_uuid, document_id, session_name) VALUES (?, ?, ?)",
            (session_uuid, document_id, session_name)
        )
        conn.commit()
    return session_uuid

def get_sessions_for_document(document_id: int) -> List[Dict]:
    """Retrieves all sessions for a specific document."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, session_uuid, session_name FROM chat_sessions WHERE document_id = ? ORDER BY id DESC",
            (document_id,)
        )
        sessions = [{"id": row[0], "uuid": row[1], "name": row[2]} for row in cursor.fetchall()]
        return sessions

def update_session_name(session_id: int, new_name: str):
    """Updates the name of an existing session."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        # Truncate new_name to a reasonable length if necessary
        truncated_name = (new_name[:75] + '...') if len(new_name) > 75 else new_name
        cursor.execute(
            "UPDATE chat_sessions SET session_name = ? WHERE id = ?",
            (truncated_name, session_id)
        )
        conn.commit()

# --- Chat History Management (No changes in this section) ---
def add_message_to_history(session_id: int, role: str, content: str):
    # ... (same as before) ...
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO chat_history (session_id, role, content) VALUES (?, ?, ?)",
            (session_id, role, content)
        )
        conn.commit()

def get_chat_history(session_id: int) -> List[Dict]:
    # ... (same as before) ...
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT role, content FROM chat_history WHERE session_id = ? ORDER BY timestamp ASC",
            (session_id,)
        )
        history = [{"role": role, "content": content} for role, content in cursor.fetchall()]
        return history

# Initialize the database when the module is first imported
init_db()