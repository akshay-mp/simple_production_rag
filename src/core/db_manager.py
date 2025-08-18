# db_manager.py
import sqlite3
import uuid
import os
from typing import List, Dict, Tuple, Optional
import logging

# --- Basic Logging Setup ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Get the project root directory (two levels up from this file)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_NAME = os.path.join(PROJECT_ROOT, "app_data.db")

class DatabaseManagerError(Exception):
    """Custom exception for database-related errors."""
    pass

def init_db():
    """Initializes the database with the new schema."""
    try:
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
            logger.info("Database initialized successfully.")
    except sqlite3.Error as e:
        logger.error(f"Database initialization failed: {e}", exc_info=True)
        raise DatabaseManagerError("Failed to initialize the database.") from e

# --- Document Management (No changes in this section) ---
def add_document_record(filename: str, redis_index_name: str):
    """Adds a new document record to the database."""
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO documents (filename, redis_index_name) VALUES (?, ?)",
                (filename, redis_index_name)
            )
            conn.commit()
            logger.info(f"Successfully added document record for {filename}.")
    except sqlite3.IntegrityError:
        logger.warning(f"Record for {filename} already exists. Skipping insertion.")
    except sqlite3.Error as e:
        logger.error(f"Failed to add document record for {filename}: {e}", exc_info=True)
        raise DatabaseManagerError(f"Failed to add record for {filename}.") from e


def get_document_info(filename: str) -> Optional[Tuple[int, str]]:
    """Retrieves document ID and Redis index name by filename."""
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, redis_index_name FROM documents WHERE filename = ?", (filename,))
            result = cursor.fetchone()
            return result if result else None
    except sqlite3.Error as e:
        logger.error(f"Failed to get document info for {filename}: {e}", exc_info=True)
        raise DatabaseManagerError(f"Failed to retrieve info for {filename}.") from e

# --- Session Management (Updated functions) ---
def create_new_session(document_id: int, session_name: str) -> str:
    """Creates a new chat session and returns the session UUID."""
    session_uuid = str(uuid.uuid4())
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO chat_sessions (session_uuid, document_id, session_name) VALUES (?, ?, ?)",
                (session_uuid, document_id, session_name)
            )
            conn.commit()
            logger.info(f"Created new session '{session_uuid}' for document ID {document_id}.")
        return session_uuid
    except sqlite3.Error as e:
        logger.error(f"Failed to create new session for document ID {document_id}: {e}", exc_info=True)
        raise DatabaseManagerError("Failed to create a new session.") from e

def get_sessions_for_document(document_id: int) -> List[Dict]:
    """Retrieves all sessions for a specific document."""
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, session_uuid, session_name FROM chat_sessions WHERE document_id = ? ORDER BY id DESC",
                (document_id,)
            )
            return [{"id": row[0], "uuid": row[1], "name": row[2]} for row in cursor.fetchall()]
    except sqlite3.Error as e:
        logger.error(f"Failed to get sessions for document ID {document_id}: {e}", exc_info=True)
        raise DatabaseManagerError("Failed to retrieve sessions.") from e

def update_session_name(session_id: int, new_name: str):
    """Updates the name of an existing session."""
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            truncated_name = (new_name[:75] + '...') if len(new_name) > 75 else new_name
            cursor.execute(
                "UPDATE chat_sessions SET session_name = ? WHERE id = ?",
                (truncated_name, session_id)
            )
            conn.commit()
            logger.info(f"Updated session name for session ID {session_id}.")
    except sqlite3.Error as e:
        logger.error(f"Failed to update session name for session ID {session_id}: {e}", exc_info=True)
        raise DatabaseManagerError("Failed to update session name.") from e

# --- Chat History Management (No changes in this section) ---
def add_message_to_history(session_id: int, role: str, content: str):
    """Adds a chat message to the history of a session."""
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO chat_history (session_id, role, content) VALUES (?, ?, ?)",
                (session_id, role, content)
            )
            conn.commit()
    except sqlite3.Error as e:
        logger.error(f"Failed to add message to history for session ID {session_id}: {e}", exc_info=True)
        raise DatabaseManagerError("Failed to save message.") from e

def get_chat_history(session_id: int) -> List[Dict]:
    """Retrieves the chat history for a specific session."""
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT role, content FROM chat_history WHERE session_id = ? ORDER BY timestamp ASC",
                (session_id,)
            )
            return [{"role": role, "content": content} for role, content in cursor.fetchall()]
    except sqlite3.Error as e:
        logger.error(f"Failed to get chat history for session ID {session_id}: {e}", exc_info=True)
        raise DatabaseManagerError("Failed to retrieve chat history.") from e

# Initialize the database when the module is first imported
init_db()