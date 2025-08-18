# chat_app.py
import streamlit as st
import os
import re
import sys
from datetime import datetime

# Add the src directory to Python path if not already there
src_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if src_path not in sys.path:
    sys.path.insert(0, src_path)

# Now we can use absolute imports
from core.rag_processor import process_pdf_and_store_in_redis
from core.db_manager import (
    get_document_info, 
    create_new_session, 
    get_sessions_for_document, 
    add_message_to_history, 
    get_chat_history,
    update_session_name
)
from config.settings import REDIS_URL, TEMP_UPLOAD_DIR
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import RetrievalQA
from langchain_redis.vectorstores import RedisVectorStore as Redis
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import nest_asyncio
from dotenv import load_dotenv

# Apply patches and load environment variables
nest_asyncio.apply()
load_dotenv()

# --- App Configuration ---
st.set_page_config(page_title="Auto-named Sessions Chat", page_icon="📚")

# --- Helper Functions (No changes here) ---
@st.cache_resource
def get_qa_chain(index_name: str, redis_url: str):
    try:
        # ... (same as before) ...
        embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
        vector_store = Redis.from_existing_index(
            embedding=embeddings, index_name=index_name, redis_url=redis_url
        )
        retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 3})
        llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0)
        return RetrievalQA.from_chain_type(
            llm=llm, chain_type="stuff", retriever=retriever, return_source_documents=True
        )
    except Exception as e:
        # Handle Google API key errors gracefully
        error_msg = str(e)
        if "API key not valid" in error_msg or "API_KEY_INVALID" in error_msg:
            raise ValueError("❌ Invalid Google API Key: Please check your GOOGLE_API_KEY in the .env file. Make sure it's a valid key")
        elif "API key" in error_msg.lower():
            raise ValueError("❌ Google API Key Error: Please verify your GOOGLE_API_KEY is correctly configured in the .env file.")
        else:
            raise ValueError(f"❌ Configuration Error: {error_msg}")

# --- UI Sidebar ---
with st.sidebar:
    st.header("📚 Document Management")
    uploaded_file = st.file_uploader("Upload your PDF file", type="pdf")

    if uploaded_file:
        doc_info = get_document_info(uploaded_file.name)
        if doc_info:
            st.session_state.document_id = doc_info[0]
            st.session_state.redis_index_name = doc_info[1]
        else:
            if st.button("Process Document"):
                # ... (processing logic is the same as before) ...
                with st.spinner("Processing document..."):
                    temp_dir = "temp_uploads"
                    if not os.path.exists(temp_dir): os.makedirs(temp_dir)
                    temp_filepath = os.path.join(temp_dir, uploaded_file.name)
                    with open(temp_filepath, "wb") as f: f.write(uploaded_file.getbuffer())
                    
                    redis_url = "redis://localhost:6379"
                    process_pdf_and_store_in_redis(temp_filepath, redis_url)
                    os.remove(temp_filepath)
                    
                    doc_info = get_document_info(uploaded_file.name)
                    st.session_state.document_id = doc_info[0]
                    st.session_state.redis_index_name = doc_info[1]
                    st.success("Document processed!")
                    st.rerun()

    # --- Session Management UI (Updated Logic) ---
    if "document_id" in st.session_state:
        st.header("💬 Session Management")
        
        if st.button("Start New Chat Session"):
            # Create a placeholder name
            placeholder_name = f"New Chat @ {datetime.now().strftime('%I:%M:%S %p')}"
            create_new_session(st.session_state.document_id, placeholder_name)
            st.rerun()

        # Display list of existing sessions
        st.session_state.sessions_list = get_sessions_for_document(st.session_state.document_id)

        if st.session_state.sessions_list:
            session_options = {s['id']: s['name'] for s in st.session_state.sessions_list}
            selected_session_id = st.radio(
                "Choose a session:",
                options=list(session_options.keys()),
                format_func=lambda x: session_options[x],
                key="session_selector"
            )
            
            if st.session_state.get("selected_session_id") != selected_session_id:
                st.session_state.selected_session_id = selected_session_id
                st.session_state.messages = get_chat_history(selected_session_id)
                st.rerun()

# --- Main App ---
st.title("Chatbot with Auto-named Sessions")

if "selected_session_id" in st.session_state:
    # Get the current session name for display
    current_session_name = "Select a session"
    for s in st.session_state.sessions_list:
        if s['id'] == st.session_state.selected_session_id:
            current_session_name = s['name']
            break
    st.header(f"Chatting in Session: {current_session_name}")

    # Display chat history
    for message in st.session_state.get("messages", []):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if user_input := st.chat_input("Ask your question..."):
        # Add and display user message
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"): st.markdown(user_input)
        add_message_to_history(st.session_state.selected_session_id, "user", user_input)

        # ---- New logic to rename session on first question ----
        if len(st.session_state.messages) == 1:
            update_session_name(st.session_state.selected_session_id, user_input)
            st.rerun()
        # ----------------------------------------------------

        # Get and display AI response
        try:
            qa_chain = get_qa_chain(st.session_state.redis_index_name, "redis://localhost:6379")
            response = qa_chain.invoke({"query": user_input})
            ai_response = response["result"]
            st.session_state.messages.append({"role": "assistant", "content": ai_response})
            with st.chat_message("assistant"): st.markdown(ai_response)
            add_message_to_history(st.session_state.selected_session_id, "assistant", ai_response)
        except ValueError as e:
            # Handle configuration errors with user-friendly messages
            error_message = str(e)
            st.error(error_message)
            st.info("💡 **How to fix:** Check your `.env` file and ensure your GOOGLE_API_KEY is properly configured.")
        except Exception as e:
            # Handle any other unexpected errors
            st.error(f"❌ An unexpected error occurred: {str(e)}")
            st.info("💡 Please check your configuration and try again.")
else:
    st.info("Please upload and process a document to begin chatting.")