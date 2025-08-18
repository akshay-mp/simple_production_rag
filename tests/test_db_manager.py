# tests/test_db_manager.py
import unittest
import tempfile
import sqlite3
import os
from unittest.mock import patch, MagicMock
import sys

# Add the src directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from core import db_manager
from core.db_manager import DatabaseManagerError


class TestDbManager(unittest.TestCase):
    
    def setUp(self):
        """Set up test database in temporary location"""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False)
        self.temp_db_path = self.temp_db.name
        self.temp_db.close()
        
        # Patch the DB_NAME to use our temporary database
        self.patcher = patch.object(db_manager, 'DB_NAME', self.temp_db_path)
        self.patcher.start()
        
        # Initialize the test database
        db_manager.init_db()
    
    def tearDown(self):
        """Clean up test database"""
        self.patcher.stop()
        if os.path.exists(self.temp_db_path):
            os.unlink(self.temp_db_path)
    
    def test_init_db(self):
        """Test database initialization"""
        # Test that all tables are created correctly
        with sqlite3.connect(self.temp_db_path) as conn:
            cursor = conn.cursor()
            
            # Check documents table
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='documents'")
            self.assertIsNotNone(cursor.fetchone())
            
            # Check chat_sessions table
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='chat_sessions'")
            self.assertIsNotNone(cursor.fetchone())
            
            # Check chat_history table
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='chat_history'")
            self.assertIsNotNone(cursor.fetchone())
    
    def test_add_document_record(self):
        """Test adding a document record"""
        filename = "test_document.pdf"
        redis_index_name = "test_index"
        
        # Add document record
        db_manager.add_document_record(filename, redis_index_name)
        
        # Verify it was added
        with sqlite3.connect(self.temp_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT filename, redis_index_name FROM documents WHERE filename = ?", (filename,))
            result = cursor.fetchone()
            
        self.assertIsNotNone(result)
        self.assertEqual(result[0], filename)
        self.assertEqual(result[1], redis_index_name)
    
    def test_add_document_record_duplicate(self):
        """Test adding duplicate document record"""
        filename = "test_document.pdf"
        redis_index_name = "test_index"
        
        # Add document record twice - should handle gracefully
        with patch('core.db_manager.logger') as mock_logger:
            db_manager.add_document_record(filename, redis_index_name)
            db_manager.add_document_record(filename, redis_index_name)
            
            # Verify the duplicate warning was logged
            mock_logger.warning.assert_called_with(f"Record for {filename} already exists. Skipping insertion.")
            
        # Verify only one record exists in database
        with sqlite3.connect(self.temp_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM documents WHERE filename = ?", (filename,))
            count = cursor.fetchone()[0]
            
        self.assertEqual(count, 1)
    
    def test_get_document_info_exists(self):
        """Test getting document info that exists"""
        filename = "test_document.pdf"
        redis_index_name = "test_index"
        
        # Add document first
        db_manager.add_document_record(filename, redis_index_name)
        
        # Get document info
        result = db_manager.get_document_info(filename)
        
        self.assertIsNotNone(result)
        self.assertEqual(result[1], redis_index_name)
    
    def test_get_document_info_not_exists(self):
        """Test getting document info that doesn't exist"""
        result = db_manager.get_document_info("nonexistent.pdf")
        self.assertIsNone(result)
    
    def test_create_new_session(self):
        """Test creating a new session"""
        # First add a document
        filename = "test_document.pdf"
        redis_index_name = "test_index"
        db_manager.add_document_record(filename, redis_index_name)
        doc_info = db_manager.get_document_info(filename)
        document_id = doc_info[0]
        
        # Create a new session
        session_name = "Test Session"
        session_uuid = db_manager.create_new_session(document_id, session_name)
        
        # Verify session was created
        self.assertIsNotNone(session_uuid)
        self.assertTrue(len(session_uuid) > 0)
        
        # Verify in database
        with sqlite3.connect(self.temp_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT session_uuid, document_id, session_name FROM chat_sessions WHERE session_uuid = ?", (session_uuid,))
            result = cursor.fetchone()
            
        self.assertIsNotNone(result)
        self.assertEqual(result[0], session_uuid)
        self.assertEqual(result[1], document_id)
        self.assertEqual(result[2], session_name)
    
    def test_get_sessions_for_document(self):
        """Test getting sessions for a document"""
        # First add a document
        filename = "test_document.pdf"
        redis_index_name = "test_index"
        db_manager.add_document_record(filename, redis_index_name)
        doc_info = db_manager.get_document_info(filename)
        document_id = doc_info[0]
        
        # Create multiple sessions
        session1_uuid = db_manager.create_new_session(document_id, "Session 1")
        session2_uuid = db_manager.create_new_session(document_id, "Session 2")
        
        # Get sessions
        sessions = db_manager.get_sessions_for_document(document_id)
        
        self.assertEqual(len(sessions), 2)
        # Sessions should be ordered by id DESC, so session2 should be first
        self.assertEqual(sessions[0]["name"], "Session 2")
        self.assertEqual(sessions[1]["name"], "Session 1")
        self.assertEqual(sessions[0]["uuid"], session2_uuid)
        self.assertEqual(sessions[1]["uuid"], session1_uuid)
    
    def test_get_sessions_for_document_empty(self):
        """Test getting sessions for document with no sessions"""
        # First add a document
        filename = "test_document.pdf"
        redis_index_name = "test_index"
        db_manager.add_document_record(filename, redis_index_name)
        doc_info = db_manager.get_document_info(filename)
        document_id = doc_info[0]
        
        # Get sessions (should be empty)
        sessions = db_manager.get_sessions_for_document(document_id)
        
        self.assertEqual(len(sessions), 0)
    
    def test_update_session_name(self):
        """Test updating session name"""
        # Set up document and session
        filename = "test_document.pdf"
        redis_index_name = "test_index"
        db_manager.add_document_record(filename, redis_index_name)
        doc_info = db_manager.get_document_info(filename)
        document_id = doc_info[0]
        
        session_uuid = db_manager.create_new_session(document_id, "Original Name")
        
        # Get session id
        sessions = db_manager.get_sessions_for_document(document_id)
        session_id = sessions[0]["id"]
        
        # Update session name
        new_name = "Updated Name"
        db_manager.update_session_name(session_id, new_name)
        
        # Verify update
        updated_sessions = db_manager.get_sessions_for_document(document_id)
        self.assertEqual(updated_sessions[0]["name"], new_name)
    
    def test_update_session_name_truncated(self):
        """Test updating session name with long name that gets truncated"""
        # Set up document and session
        filename = "test_document.pdf"
        redis_index_name = "test_index"
        db_manager.add_document_record(filename, redis_index_name)
        doc_info = db_manager.get_document_info(filename)
        document_id = doc_info[0]
        
        session_uuid = db_manager.create_new_session(document_id, "Original Name")
        
        # Get session id
        sessions = db_manager.get_sessions_for_document(document_id)
        session_id = sessions[0]["id"]
        
        # Update with very long name
        long_name = "A" * 100  # 100 characters
        db_manager.update_session_name(session_id, long_name)
        
        # Verify truncation
        updated_sessions = db_manager.get_sessions_for_document(document_id)
        expected_name = "A" * 75 + "..."
        self.assertEqual(updated_sessions[0]["name"], expected_name)
    
    def test_add_message_to_history(self):
        """Test adding message to chat history"""
        # Set up document and session
        filename = "test_document.pdf"
        redis_index_name = "test_index"
        db_manager.add_document_record(filename, redis_index_name)
        doc_info = db_manager.get_document_info(filename)
        document_id = doc_info[0]
        
        session_uuid = db_manager.create_new_session(document_id, "Test Session")
        sessions = db_manager.get_sessions_for_document(document_id)
        session_id = sessions[0]["id"]
        
        # Add message
        role = "user"
        content = "Hello, world!"
        db_manager.add_message_to_history(session_id, role, content)
        
        # Verify message was added
        with sqlite3.connect(self.temp_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT role, content FROM chat_history WHERE session_id = ?", (session_id,))
            result = cursor.fetchone()
            
        self.assertIsNotNone(result)
        self.assertEqual(result[0], role)
        self.assertEqual(result[1], content)
    
    def test_get_chat_history(self):
        """Test getting chat history"""
        # Set up document and session
        filename = "test_document.pdf"
        redis_index_name = "test_index"
        db_manager.add_document_record(filename, redis_index_name)
        doc_info = db_manager.get_document_info(filename)
        document_id = doc_info[0]
        
        session_uuid = db_manager.create_new_session(document_id, "Test Session")
        sessions = db_manager.get_sessions_for_document(document_id)
        session_id = sessions[0]["id"]
        
        # Add multiple messages
        db_manager.add_message_to_history(session_id, "user", "Hello")
        db_manager.add_message_to_history(session_id, "assistant", "Hi there!")
        db_manager.add_message_to_history(session_id, "user", "How are you?")
        
        # Get chat history
        history = db_manager.get_chat_history(session_id)
        
        self.assertEqual(len(history), 3)
        self.assertEqual(history[0]["role"], "user")
        self.assertEqual(history[0]["content"], "Hello")
        self.assertEqual(history[1]["role"], "assistant")
        self.assertEqual(history[1]["content"], "Hi there!")
        self.assertEqual(history[2]["role"], "user")
        self.assertEqual(history[2]["content"], "How are you?")
    
    def test_get_chat_history_empty(self):
        """Test getting empty chat history"""
        # Set up document and session
        filename = "test_document.pdf"
        redis_index_name = "test_index"
        db_manager.add_document_record(filename, redis_index_name)
        doc_info = db_manager.get_document_info(filename)
        document_id = doc_info[0]
        
        session_uuid = db_manager.create_new_session(document_id, "Test Session")
        sessions = db_manager.get_sessions_for_document(document_id)
        session_id = sessions[0]["id"]
        
        # Get chat history (should be empty)
        history = db_manager.get_chat_history(session_id)
        
        self.assertEqual(len(history), 0)

    # --- Error Handling Tests ---
    
    @patch('core.db_manager.sqlite3.connect')
    def test_init_db_error(self, mock_connect):
        """Test database initialization error handling"""
        # Mock a database error during initialization
        mock_connect.side_effect = sqlite3.Error("Database connection failed")
        
        with self.assertRaises(DatabaseManagerError) as context:
            db_manager.init_db()
        
        self.assertIn("Failed to initialize the database", str(context.exception))
    
    @patch('core.db_manager.sqlite3.connect')
    def test_add_document_record_error(self, mock_connect):
        """Test add document record error handling"""
        # Mock a database error
        mock_connect.side_effect = sqlite3.Error("Database error")
        
        with self.assertRaises(DatabaseManagerError) as context:
            db_manager.add_document_record("test.pdf", "test_index")
        
        self.assertIn("Failed to add record for test.pdf", str(context.exception))
    
    @patch('core.db_manager.sqlite3.connect')
    def test_get_document_info_error(self, mock_connect):
        """Test get document info error handling"""
        # Mock a database error
        mock_connect.side_effect = sqlite3.Error("Database error")
        
        with self.assertRaises(DatabaseManagerError) as context:
            db_manager.get_document_info("test.pdf")
        
        self.assertIn("Failed to retrieve info for test.pdf", str(context.exception))
    
    @patch('core.db_manager.sqlite3.connect')
    def test_create_new_session_error(self, mock_connect):
        """Test create new session error handling"""
        # Mock a database error
        mock_connect.side_effect = sqlite3.Error("Database error")
        
        with self.assertRaises(DatabaseManagerError) as context:
            db_manager.create_new_session(1, "Test Session")
        
        self.assertIn("Failed to create a new session", str(context.exception))
    
    @patch('core.db_manager.sqlite3.connect')
    def test_get_sessions_for_document_error(self, mock_connect):
        """Test get sessions for document error handling"""
        # Mock a database error
        mock_connect.side_effect = sqlite3.Error("Database error")
        
        with self.assertRaises(DatabaseManagerError) as context:
            db_manager.get_sessions_for_document(1)
        
        self.assertIn("Failed to retrieve sessions", str(context.exception))
    
    @patch('core.db_manager.sqlite3.connect')
    def test_update_session_name_error(self, mock_connect):
        """Test update session name error handling"""
        # Mock a database error
        mock_connect.side_effect = sqlite3.Error("Database error")
        
        with self.assertRaises(DatabaseManagerError) as context:
            db_manager.update_session_name(1, "New Name")
        
        self.assertIn("Failed to update session name", str(context.exception))
    
    @patch('core.db_manager.sqlite3.connect')
    def test_add_message_to_history_error(self, mock_connect):
        """Test add message to history error handling"""
        # Mock a database error
        mock_connect.side_effect = sqlite3.Error("Database error")
        
        with self.assertRaises(DatabaseManagerError) as context:
            db_manager.add_message_to_history(1, "user", "test message")
        
        self.assertIn("Failed to save message", str(context.exception))
    
    @patch('core.db_manager.sqlite3.connect')
    def test_get_chat_history_error(self, mock_connect):
        """Test get chat history error handling"""
        # Mock a database error
        mock_connect.side_effect = sqlite3.Error("Database error")
        
        with self.assertRaises(DatabaseManagerError) as context:
            db_manager.get_chat_history(1)
        
        self.assertIn("Failed to retrieve chat history", str(context.exception))


if __name__ == '__main__':
    unittest.main()
