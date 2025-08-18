# tests/test_rag_processor.py
import unittest
from unittest.mock import patch, MagicMock
import os
import sys

# Add the src directory to the Python path to allow for module imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from core.rag_processor import process_pdf_and_store_in_redis, RAGProcessorError
from core.db_manager import DatabaseManagerError

class TestRagProcessor(unittest.TestCase):

    @patch('core.rag_processor.add_document_record')
    @patch('core.rag_processor.Redis')
    @patch('core.rag_processor.GoogleGenerativeAIEmbeddings')
    @patch('core.rag_processor.PyPDFLoader')
    @patch('core.rag_processor.os.path.exists')
    def test_process_pdf_and_store_in_redis(
        self,
        mock_exists,
        mock_pypdf_loader,
        mock_embeddings,
        mock_redis,
        mock_add_document_record
    ):
        """
        Tests the end-to-end PDF processing and storage functionality with mocked dependencies.
        """
        # --- 1. Setup Mocks ---

        # Mock file path and Redis URL
        test_file_path = "/path/to/sample document with spaces.pdf"
        test_redis_url = "redis://mock-host:6379"

        # Mock file existence check
        mock_exists.return_value = True

        # Mock PyPDFLoader
        mock_loader_instance = MagicMock()
        mock_documents = [MagicMock()]  # Simulate a list of loaded documents
        mock_loader_instance.load_and_split.return_value = mock_documents
        mock_pypdf_loader.return_value = mock_loader_instance

        # Mock Embeddings
        mock_embeddings_instance = MagicMock()
        mock_embeddings.return_value = mock_embeddings_instance

        # Mock Redis.from_documents
        mock_redis.from_documents.return_value = None

        # Mock the database function
        mock_add_document_record.return_value = None

        # --- 2. Execute the Function ---
        
        result_index_name = process_pdf_and_store_in_redis(test_file_path, test_redis_url)

        # --- 3. Assertions ---

        # Assert that the function returns the correctly sanitized index name
        expected_index_name = "rag_idx:sample_document_with_spaces"
        self.assertEqual(result_index_name, expected_index_name)

        # Verify PyPDFLoader was called correctly
        mock_pypdf_loader.assert_called_once_with(test_file_path)
        mock_loader_instance.load_and_split.assert_called_once()

        # Verify Embeddings were initialized
        mock_embeddings.assert_called_once_with(model="models/embedding-001")

        # Verify Redis vector store was called with the correct parameters
        mock_redis.from_documents.assert_called_once_with(
            mock_documents,
            mock_embeddings_instance,
            redis_url=test_redis_url,
            index_name=expected_index_name
        )

        # Verify the database record function was called correctly
        mock_add_document_record.assert_called_once_with(
            "sample document with spaces.pdf", 
            expected_index_name
        )

    # --- Error Handling Tests ---

    def test_process_pdf_file_not_found(self):
        """Test processing a PDF file that doesn't exist"""
        nonexistent_file = "/path/to/nonexistent.pdf"
        redis_url = "redis://mock-host:6379"
        
        with self.assertRaises(RAGProcessorError) as context:
            process_pdf_and_store_in_redis(nonexistent_file, redis_url)
        
        self.assertIn("File not found: nonexistent.pdf", str(context.exception))

    @patch('core.rag_processor.add_document_record')
    @patch('core.rag_processor.Redis')
    @patch('core.rag_processor.GoogleGenerativeAIEmbeddings')
    @patch('core.rag_processor.PyPDFLoader')
    @patch('os.path.exists')
    def test_process_pdf_empty_document(
        self, 
        mock_exists,
        mock_pypdf_loader, 
        mock_embeddings, 
        mock_redis, 
        mock_add_document_record
    ):
        """Test processing a PDF that returns no content"""
        mock_exists.return_value = True
        test_file_path = "/path/to/empty.pdf"
        test_redis_url = "redis://mock-host:6379"
        
        # Mock PyPDFLoader to return empty documents
        mock_loader_instance = MagicMock()
        mock_loader_instance.load_and_split.return_value = []  # Empty document list
        mock_pypdf_loader.return_value = mock_loader_instance
        
        with self.assertRaises(RAGProcessorError) as context:
            process_pdf_and_store_in_redis(test_file_path, test_redis_url)
        
        self.assertIn("Could not extract any content from the PDF", str(context.exception))

    @patch('core.rag_processor.add_document_record')
    @patch('core.rag_processor.Redis')
    @patch('core.rag_processor.GoogleGenerativeAIEmbeddings')
    @patch('core.rag_processor.PyPDFLoader')
    @patch('os.path.exists')
    def test_process_pdf_database_error(
        self, 
        mock_exists,
        mock_pypdf_loader, 
        mock_embeddings, 
        mock_redis, 
        mock_add_document_record
    ):
        """Test processing a PDF when database error occurs"""
        mock_exists.return_value = True
        test_file_path = "/path/to/test.pdf"
        test_redis_url = "redis://mock-host:6379"
        
        # Mock successful PDF processing
        mock_loader_instance = MagicMock()
        mock_documents = [MagicMock()]
        mock_loader_instance.load_and_split.return_value = mock_documents
        mock_pypdf_loader.return_value = mock_loader_instance
        
        mock_embeddings_instance = MagicMock()
        mock_embeddings.return_value = mock_embeddings_instance
        
        mock_redis.from_documents.return_value = None
        
        # Mock database error
        mock_add_document_record.side_effect = DatabaseManagerError("Database connection failed")
        
        with self.assertRaises(DatabaseManagerError) as context:
            process_pdf_and_store_in_redis(test_file_path, test_redis_url)
        
        self.assertIn("Database connection failed", str(context.exception))

    @patch('core.rag_processor.add_document_record')
    @patch('core.rag_processor.Redis')
    @patch('core.rag_processor.GoogleGenerativeAIEmbeddings')
    @patch('core.rag_processor.PyPDFLoader')
    @patch('os.path.exists')
    def test_process_pdf_redis_error(
        self, 
        mock_exists,
        mock_pypdf_loader, 
        mock_embeddings, 
        mock_redis, 
        mock_add_document_record
    ):
        """Test processing a PDF when Redis error occurs"""
        mock_exists.return_value = True
        test_file_path = "/path/to/test.pdf"
        test_redis_url = "redis://mock-host:6379"
        
        # Mock successful PDF loading
        mock_loader_instance = MagicMock()
        mock_documents = [MagicMock()]
        mock_loader_instance.load_and_split.return_value = mock_documents
        mock_pypdf_loader.return_value = mock_loader_instance
        
        mock_embeddings_instance = MagicMock()
        mock_embeddings.return_value = mock_embeddings_instance
        
        # Mock Redis error
        mock_redis.from_documents.side_effect = Exception("Redis connection failed")
        
        with self.assertRaises(RAGProcessorError) as context:
            process_pdf_and_store_in_redis(test_file_path, test_redis_url)
        
        self.assertIn("An unexpected error occurred during document processing", str(context.exception))

    @patch('core.rag_processor.add_document_record')
    @patch('core.rag_processor.Redis')
    @patch('core.rag_processor.GoogleGenerativeAIEmbeddings')
    @patch('core.rag_processor.PyPDFLoader')
    @patch('os.path.exists')
    def test_process_pdf_pdf_loader_error(
        self, 
        mock_exists,
        mock_pypdf_loader, 
        mock_embeddings, 
        mock_redis, 
        mock_add_document_record
    ):
        """Test processing a PDF when PDF loader fails"""
        mock_exists.return_value = True
        test_file_path = "/path/to/corrupted.pdf"
        test_redis_url = "redis://mock-host:6379"
        
        # Mock PDF loader error
        mock_pypdf_loader.side_effect = Exception("PDF parsing failed")
        
        with self.assertRaises(RAGProcessorError) as context:
            process_pdf_and_store_in_redis(test_file_path, test_redis_url)
        
        self.assertIn("An unexpected error occurred during document processing", str(context.exception))

    @patch('core.rag_processor.add_document_record')
    @patch('core.rag_processor.Redis')
    @patch('core.rag_processor.GoogleGenerativeAIEmbeddings')
    @patch('core.rag_processor.PyPDFLoader')
    @patch('os.path.exists')
    def test_process_pdf_embeddings_error(
        self, 
        mock_exists,
        mock_pypdf_loader, 
        mock_embeddings, 
        mock_redis, 
        mock_add_document_record
    ):
        """Test processing a PDF when embeddings creation fails"""
        mock_exists.return_value = True
        test_file_path = "/path/to/test.pdf"
        test_redis_url = "redis://mock-host:6379"
        
        # Mock successful PDF loading
        mock_loader_instance = MagicMock()
        mock_documents = [MagicMock()]
        mock_loader_instance.load_and_split.return_value = mock_documents
        mock_pypdf_loader.return_value = mock_loader_instance
        
        # Mock embeddings error
        mock_embeddings.side_effect = Exception("API key not found")
        
        with self.assertRaises(RAGProcessorError) as context:
            process_pdf_and_store_in_redis(test_file_path, test_redis_url)
        
        self.assertIn("An unexpected error occurred during document processing", str(context.exception))

if __name__ == '__main__':
    unittest.main()
