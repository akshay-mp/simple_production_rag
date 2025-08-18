# tests/test_settings.py
import unittest
import os
from unittest.mock import patch, MagicMock
import sys

# Add the src directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))


class TestSettings(unittest.TestCase):
    
    def setUp(self):
        """Clean up any previously imported settings module"""
        if 'config.settings' in sys.modules:
            del sys.modules['config.settings']
        if 'config' in sys.modules:
            del sys.modules['config']
    
    @patch('dotenv.load_dotenv')
    def test_default_settings(self, mock_load_dotenv):
        """Test default settings when environment variables are not set"""
        # Set only required GOOGLE_API_KEY to avoid ValueError
        with patch.dict(os.environ, {'GOOGLE_API_KEY': 'test_key'}, clear=True):
            # Import after patching environment
            import config.settings as settings
            
            self.assertEqual(settings.REDIS_URL, "redis://localhost:6379")
            self.assertEqual(settings.GOOGLE_API_KEY, "test_key")
            self.assertEqual(settings.EMBEDDING_MODEL, "models/embedding-001")
            self.assertEqual(settings.CHAT_MODEL, "gemini-2.0-flash")
            self.assertEqual(settings.DATABASE_NAME, "app_data.db")
            self.assertEqual(settings.DEFAULT_CHUNK_SIZE, 1000)
            self.assertEqual(settings.DEFAULT_CHUNK_OVERLAP, 150)
            self.assertEqual(settings.TEMP_UPLOAD_DIR, "temp_uploads")
            self.assertEqual(settings.MAX_FILE_SIZE_MB, 50)
            self.assertEqual(settings.APP_TITLE, "Redis RAG Chat System")
            self.assertEqual(settings.PAGE_ICON, "📚")
            mock_load_dotenv.assert_called_once()
    
    @patch('dotenv.load_dotenv')
    def test_custom_settings(self, mock_load_dotenv):
        """Test custom settings when environment variables are set"""
        custom_env = {
            'REDIS_URL': 'redis://custom:6380',
            'GOOGLE_API_KEY': 'custom_google_key',
            'EMBEDDING_MODEL': 'custom_embedding_model',
            'CHAT_MODEL': 'custom_chat_model',
            'DATABASE_NAME': 'custom_db.db',
            'CHUNK_SIZE': '2000',
            'CHUNK_OVERLAP': '300',
            'TEMP_UPLOAD_DIR': 'custom_uploads',
            'MAX_FILE_SIZE_MB': '100',
            'APP_TITLE': 'Custom App Title',
            'PAGE_ICON': '🔥'
        }
        
        with patch.dict(os.environ, custom_env, clear=True):
            # Import after patching environment
            import config.settings as settings
            
            self.assertEqual(settings.REDIS_URL, "redis://custom:6380")
            self.assertEqual(settings.GOOGLE_API_KEY, "custom_google_key")
            self.assertEqual(settings.EMBEDDING_MODEL, "custom_embedding_model")
            self.assertEqual(settings.CHAT_MODEL, "custom_chat_model")
            self.assertEqual(settings.DATABASE_NAME, "custom_db.db")
            self.assertEqual(settings.DEFAULT_CHUNK_SIZE, 2000)
            self.assertEqual(settings.DEFAULT_CHUNK_OVERLAP, 300)
            self.assertEqual(settings.TEMP_UPLOAD_DIR, "custom_uploads")
            self.assertEqual(settings.MAX_FILE_SIZE_MB, 100)
            self.assertEqual(settings.APP_TITLE, "Custom App Title")
            self.assertEqual(settings.PAGE_ICON, "🔥")
            mock_load_dotenv.assert_called_once()
    
    @patch('dotenv.load_dotenv')
    def test_missing_google_api_key_raises_error(self, mock_load_dotenv):
        """Test that missing GOOGLE_API_KEY raises ValueError"""
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError) as context:
                import config.settings as settings
        
            self.assertIn("GOOGLE_API_KEY environment variable is required", str(context.exception))
    
    @patch('dotenv.load_dotenv')
    def test_integer_conversion(self, mock_load_dotenv):
        """Test integer conversion for numeric environment variables"""
        custom_env = {
            'GOOGLE_API_KEY': 'test_key',
            'CHUNK_SIZE': '5000',
            'CHUNK_OVERLAP': '500',
            'MAX_FILE_SIZE_MB': '200'
        }
        
        with patch.dict(os.environ, custom_env, clear=True):
            import config.settings as settings
            
            # Verify they are integers
            self.assertIsInstance(settings.DEFAULT_CHUNK_SIZE, int)
            self.assertIsInstance(settings.DEFAULT_CHUNK_OVERLAP, int)
            self.assertIsInstance(settings.MAX_FILE_SIZE_MB, int)
            
            # Verify values
            self.assertEqual(settings.DEFAULT_CHUNK_SIZE, 5000)
            self.assertEqual(settings.DEFAULT_CHUNK_OVERLAP, 500)
            self.assertEqual(settings.MAX_FILE_SIZE_MB, 200)


if __name__ == '__main__':
    unittest.main()
