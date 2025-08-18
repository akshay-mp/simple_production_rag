# rag_processor.py

import os
import re
import logging
# Import our new database function
from .db_manager import add_document_record, DatabaseManagerError
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_redis.vectorstores import RedisVectorStore as Redis

# --- Basic Logging Setup ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class RAGProcessorError(Exception):
    """Custom exception for user-facing errors in the RAG processing pipeline."""
    pass

def process_pdf_and_store_in_redis(file_path: str, redis_url: str):
    """
    Loads a PDF, processes it, stores it in Redis, and records it in the database.
    Raises RAGProcessorError for user-facing issues.
    """
    logger.info(f"--- Starting to process {file_path} ---")
    
    if not os.path.exists(file_path):
        raise RAGProcessorError(f"File not found: {os.path.basename(file_path)}")

    try:
        # 1. Sanitize filename and create a unique Redis index name
        file_name = os.path.basename(file_path)
        base_name = os.path.splitext(file_name)[0]
        sanitized_name = re.sub(r'[^a-zA-Z0-9_-]', '', base_name.replace(' ', '_'))
        index_name = f"rag_idx:{sanitized_name}"
        logger.info(f"Generated Redis Index Name: {index_name}")

        # 2. Load and process the document
        logger.info("Loading and splitting the document...")
        loader = PyPDFLoader(file_path)
        documents = loader.load_and_split(
            text_splitter=RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
        )
        if not documents:
            raise RAGProcessorError("Could not extract any content from the PDF. The document might be empty or corrupted.")
        
        # 3. Create embeddings and store in Redis
        logger.info("Creating embeddings and storing in Redis...")
        embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
        Redis.from_documents(
            documents,
            embeddings,
            redis_url=redis_url,
            index_name=index_name
        )
        
        # 4. NEW: Add a record to our SQLite database
        logger.info("Adding document record to the database...")
        add_document_record(file_name, index_name)
        
        logger.info(f"--- Successfully stored vectors and added DB record for '{index_name}' ---")
        
        return index_name

    except (DatabaseManagerError, RAGProcessorError) as e:
        # Re-raise user-facing or database errors directly
        logger.error(f"A known error occurred: {e}")
        raise
    except Exception as e:
        # Log the full technical error
        logger.error(f"An unexpected error occurred while processing '{file_path}': {e}", exc_info=True)
        # Raise a generic, user-friendly error
        raise RAGProcessorError(
            "An unexpected error occurred during document processing. "
            "Please check the application logs for more details."
        )
