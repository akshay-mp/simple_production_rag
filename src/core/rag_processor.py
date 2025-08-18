# rag_processor.py

import os
import re
# Import our new database function
from .db_manager import add_document_record
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_redis.vectorstores import RedisVectorStore as Redis


def process_pdf_and_store_in_redis(file_path: str, redis_url: str):
    """
    Loads a PDF, processes it, stores it in Redis, and records it in the database.
    """
    print(f"--- Starting to process {file_path} ---")

    # 1. Sanitize filename and create a unique Redis index name
    file_name = os.path.basename(file_path)
    base_name = os.path.splitext(file_name)[0]
    sanitized_name = re.sub(r'[^a-zA-Z0-9_-]', '', base_name.replace(' ', '_'))
    index_name = f"rag_idx:{sanitized_name}"
    print(f"Generated Redis Index Name: {index_name}")

    # 2. Load and process the document (same as before)
    loader = PyPDFLoader(file_path)
    documents = loader.load_and_split(
        text_splitter=RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    )
    
    # 3. Create embeddings and store in Redis (same as before)
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    Redis.from_documents(
        documents,
        embeddings,
        redis_url=redis_url,
        index_name=index_name
    )
    
    # 4. NEW: Add a record to our SQLite database
    add_document_record(file_name, index_name)
    print(f"--- Successfully stored vectors and added DB record for '{index_name}' ---")
    
    return index_name