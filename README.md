# Redis RAG Chat System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/release/python-3120/)

This project provides a powerful, production-ready Retrieval-Augmented Generation (RAG) system. It leverages the speed of Redis for vector storage, the intelligence of Google's Gemini AI for embeddings and chat, and the simplicity of Streamlit for a user-friendly interface.

Instantly turn your PDF documents into an interactive knowledge base. Upload a file, and the system automatically processes, chunks, and indexes the content. Then, ask questions in a natural chat interface and get context-aware answers backed by your document's data.

<!-- Optional: Add a screenshot or GIF of the application in action -->
<!-- ![App Screenshot](docs/images/screenshot.png) -->

## Features

- 📄 **Effortless PDF Processing**: Upload PDF documents directly through the web UI.
- 🔍 **High-Speed Retrieval**: Uses Redis's vector similarity search for fast and accurate document retrieval.
- 💬 **Conversational AI**: Powered by Google's Gemini for intelligent, context-aware chat.
- 🗂️ **Automatic Session Management**: Chat sessions are automatically saved, named, and managed.
- 📚 **Multi-Document Support**: Each uploaded document gets its own separate, queryable vector index.
- 💾 **Persistent Storage**: SQLite database for storing metadata and chat history.
- 🐳 **Containerized**: Comes with `Dockerfile` and `docker-compose.yml` for easy deployment.

## Project Structure

```
redis_rag_system/
├── src/
│   ├── core/              # Core business logic
│   │   ├── rag_processor.py   # PDF processing and vector storage
│   │   └── db_manager.py      # Database operations
│   ├── ui/                # User interface
│   │   └── chat_app.py        # Streamlit chat application
│   └── config/            # Configuration
│       └── settings.py        # Application settings
├── tests/                 # Test files
├── scripts/              # Utility scripts
├── docs/                 # Documentation
├── data/sample/          # Sample data files
└── requirements.txt      # Python dependencies
```

## Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd redis_rag_system
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Redis**
   - Install Redis locally or use a cloud instance.
   - The default connection URL is `redis://localhost:6379`.

4. **Configure Environment**
   Create a `.env` file by copying the example and then edit it with your Google API key.
   ```bash
   cp .env.example .env
   ```

5. **Run the Application**
   ```bash
   streamlit run src/ui/chat_app.py
   ```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GOOGLE_API_KEY` | Your Google AI API key (required). | - |
| `REDIS_URL` | The connection URL for your Redis instance. | `redis://localhost:6379` |
| `EMBEDDING_MODEL` | The Google model for creating embeddings. | `models/embedding-001` |
| `CHAT_MODEL` | The Google model for generating chat responses. | `gemini-2.0-flash` |
| `DATABASE_NAME` | The name of the SQLite database file. | `app_data.db` |

## Usage

1. **Upload a PDF**: Use the sidebar in the web interface to upload your PDF document.
2. **Process Document**: Click the "Process Document" button to create and store the vector embeddings.
3. **Start Chat**: Create a new chat session from the sidebar.
4. **Ask Questions**: The system will now answer questions using the context from your document.

## Architecture

- **Vector Storage**: Redis with vector similarity search (VSS).
- **Embeddings**: Google's `embedding-001` model.
- **Chat Model**: Google's `gemini-2.0-flash`.
- **Database**: SQLite for metadata and chat session history.
- **UI**: Streamlit for the interactive web interface.

## Development

### Running Tests
To run the test suite, execute the following command from the root directory:
```bash
python -m pytest tests/
```

### Code Style
The project follows PEP 8 standards and is formatted with Black.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
