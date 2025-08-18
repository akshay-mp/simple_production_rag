# Redis RAG Chat System - arc42 Documentation

**Version:** 1.1  
**Date:** August 17, 2025  
**Status:** Updated - PlantUML Diagrams Fixed

---

## PlantUML Diagrams Overview

This documentation includes comprehensive PlantUML diagrams that have been standardized and fixed:

### Architecture Diagrams (`architecture/`)
- `business_context.puml` - Business context and external dependencies  
- `technical_context.puml` - Technical components and relationships
- `whitebox_overall_system.puml` - Internal system structure
- `development_environment.puml` - Local development setup
- `production_environment.puml` - Docker production deployment

### System Component Flows (`system_components/`)
- `document_processing_flow.puml` - PDF upload and vectorization process
- `session_management_flow.puml` - Chat session management
- `chat_query_flow.puml` - Query processing and response generation

### Recent Fixes Applied
✅ Added proper diagram naming conventions  
✅ Standardized theming across all diagrams  
✅ Added descriptive titles to all diagrams  
✅ Fixed incomplete sequence flows  
✅ Corrected numbering sequences  
✅ Enhanced component relationships and labels  
✅ Moved misplaced files to correct locations  

## Table of Contents

1. [Introduction and Goals](#1-introduction-and-goals)
2. [Architecture Constraints](#2-architecture-constraints)
3. [System Scope and Context](#3-system-scope-and-context)
4. [Solution Strategy](#4-solution-strategy)
5. [Building Block View](#5-building-block-view)
6. [Runtime View](#6-runtime-view)
7. [Deployment View](#7-deployment-view)
8. [Cross-cutting Concepts](#8-cross-cutting-concepts)
9. [Architectural Decisions](#9-architectural-decisions)
10. [Quality Requirements](#10-quality-requirements)
11. [Risks and Technical Debts](#11-risks-and-technical-debts)
12. [Glossary](#12-glossary)

---

## 1. Introduction and Goals

### 1.1 Requirements Overview

The Redis RAG Chat System is a document-based question-answering system that enables users to upload PDF documents, process them into vector embeddings, and interact with the content through a conversational interface powered by Google's Gemini AI.

**Key Functional Requirements:**
- Upload and process PDF documents
- Generate vector embeddings for document content
- Store vectors in Redis for efficient retrieval
- Provide conversational interface for document queries
- Maintain chat session history
- Support multiple documents with separate indices

### 1.2 Quality Goals

| Priority | Quality Goal | Scenario |
|----------|-------------|----------|
| 1 | Performance | Response time < 3 seconds for typical queries |
| 2 | Usability | Intuitive web interface, minimal learning curve |
| 3 | Scalability | Support multiple concurrent users and documents |
| 4 | Reliability | 99% uptime, graceful error handling |
| 5 | Maintainability | Modular architecture, clear separation of concerns |

### 1.3 Stakeholders

| Role | Contact | Expectations |
|------|---------|-------------|
| End Users | - | Easy document upload and natural conversation |
| Developers | Development Team | Clean, maintainable code architecture |
| System Administrators | Ops Team | Easy deployment and monitoring |
| Data Scientists | ML Team | Accurate retrieval and relevant responses |

---

## 2. Architecture Constraints

### 2.1 Technical Constraints

| Constraint | Background |
|------------|------------|
| Python 3.8+ | Required for LangChain and modern ML libraries |
| Redis | Chosen for vector storage and similarity search |
| Google AI Services | Gemini API for embeddings and chat completion |
| Streamlit | Selected for rapid UI development |
| SQLite | Lightweight database for metadata storage |

### 2.2 Organizational Constraints

| Constraint | Background |
|------------|------------|
| Open Source Libraries | Preference for open-source solutions |
| Cloud-Native | Must be deployable in containerized environments |
| API-First | External dependencies via REST APIs |

### 2.3 Conventions

- **Code Style:** PEP 8 compliance
- **Documentation:** arc42 template
- **Version Control:** Git with semantic versioning
- **Testing:** Pytest framework

---

## 3. System Scope and Context

### 3.1 Business Context

```
┌─────────────┐    ┌──────────────────────┐    ┌─────────────┐
│   User      │───▶│   RAG Chat System    │───▶│  Google AI  │
│             │    │                      │    │   Services  │
└─────────────┘    └──────────────────────┘    └─────────────┘
                            │
                            ▼
                   ┌─────────────┐
                   │   Redis     │
                   │  (Vectors)  │
                   └─────────────┘
```

**External Interfaces:**
- **User Interface:** Web browser accessing Streamlit app
- **Google AI API:** Embedding generation and chat completion
- **Redis Server:** Vector storage and similarity search
- **File System:** PDF document storage

### 3.2 Technical Context

```
┌─────────────────┐
│   Streamlit UI  │
└─────────┬───────┘
          │
┌─────────▼───────┐
│  Chat App       │
│  (UI Layer)     │
└─────────┬───────┘
          │
┌─────────▼───────┐
│  Core Services  │
│  - RAG Processor│
│  - DB Manager   │
└─────────┬───────┘
          │
    ┌─────┼─────┐
    │     │     │
┌───▼─┐ ┌─▼──┐ ┌▼──────┐
│Redis│ │SQLite│ │Google│
│     │ │     │ │  AI  │
└─────┘ └────┘ └──────┘
```

---

## 4. Solution Strategy

### 4.1 Technology Decisions

| Decision | Rationale |
|----------|-----------|
| **Redis for Vector Storage** | Native vector similarity search, high performance |
| **LangChain Framework** | Simplified RAG pipeline development |
| **Google Gemini AI** | State-of-the-art embeddings and chat capabilities |
| **Streamlit** | Rapid prototyping, built-in chat components |
| **SQLite** | Lightweight, serverless database for metadata |

### 4.2 Top-level Decomposition

The system follows a layered architecture:

1. **Presentation Layer:** Streamlit UI for user interaction
2. **Business Logic Layer:** RAG processing and session management
3. **Data Access Layer:** Redis and SQLite interfaces
4. **External Services:** Google AI API integration

### 4.3 Quality Achievement

- **Performance:** Cached embeddings, efficient vector search
- **Scalability:** Stateless design, external storage
- **Maintainability:** Clear separation of concerns, modular design
- **Usability:** Intuitive chat interface, automatic session naming

---

## 5. Building Block View

### 5.1 Whitebox Overall System

```
┌─────────────────────────────────────────────┐
│           Redis RAG Chat System             │
├─────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────────────┐   │
│  │ UI Module   │  │   Core Module       │   │
│  │             │  │                     │   │
│  │ chat_app.py │◄─┤ rag_processor.py   │   │
│  │             │  │ db_manager.py      │   │
│  └─────────────┘  └─────────────────────┘   │
│                                             │
│  ┌─────────────────────────────────────────┤
│  │         Config Module               │   │
│  │         settings.py                 │   │
│  └─────────────────────────────────────────┘
└─────────────────────────────────────────────┘
        │              │              │
        ▼              ▼              ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│   Redis     │ │   SQLite    │ │  Google AI  │
│ (Vectors)   │ │ (Metadata)  │ │   Services  │
└─────────────┘ └─────────────┘ └─────────────┘
```

### 5.2 Level 1 - Core Modules

#### 5.2.1 UI Module (`src/ui/`)
**Purpose:** User interface and interaction handling

**Components:**
- `chat_app.py`: Streamlit application with chat interface

**Interfaces:**
- Input: User file uploads, chat messages
- Output: Processed responses, session management UI

#### 5.2.2 Core Module (`src/core/`)
**Purpose:** Business logic and document processing

**Components:**
- `rag_processor.py`: PDF processing and vector generation
- `db_manager.py`: Database operations and session management

**Interfaces:**
- Input: PDF files, user queries, session data
- Output: Vector embeddings, chat responses, session metadata

#### 5.2.3 Config Module (`src/config/`)
**Purpose:** Configuration management and settings

**Components:**
- `settings.py`: Environment variables and application configuration

---

## 6. Runtime View

### 6.1 Document Processing Flow

```
User ─┐
      │ 1. Upload PDF
      ▼
┌─────────────┐  2. Process PDF  ┌─────────────────┐
│  Streamlit  │─────────────────▶│  RAG Processor  │
│     UI      │                  │                 │
└─────────────┘                  └─────────┬───────┘
      │                                    │ 3. Generate
      │ 8. Confirm Success                 │    Embeddings
      │                                    ▼
      │                          ┌─────────────────┐
      │                          │   Google AI     │
      │                          │   Embeddings    │
      │                          └─────────┬───────┘
      │                                    │ 4. Return
      │                                    │    Vectors
┌─────▼─────┐  7. Save Metadata  ┌────────▼───────┐
│ SQLite DB │◄──────────────────│  RAG Processor │
└───────────┘                   │   (continued)   │
                                └─────────┬──────┘
                                          │ 5. Store
                                          │    Vectors
                                          ▼
                                ┌─────────────────┐
                                │     Redis       │
                                │  Vector Store   │
                                └─────────────────┘
```

### 6.2 Chat Query Flow

```
User ─┐
      │ 1. Send Query
      ▼
┌─────────────┐  2. Process Query ┌─────────────────┐
│  Streamlit  │──────────────────▶│   Chat Logic    │
│     UI      │                   │                 │
└─────────────┘                   └─────────┬───────┘
      ▲                                     │ 3. Vector
      │ 9. Display Response                 │    Search
      │                                     ▼
      │                           ┌─────────────────┐
      │                           │     Redis       │
      │                           │  Vector Store   │
      │                           └─────────┬───────┘
      │                                     │ 4. Return
      │                                     │ Relevant Docs
┌─────┼─────┐  8. Save to History ┌────────▼───────┐
│ SQLite DB │◄─────────────────────│   Chat Logic   │
└───────────┘                     │   (continued)  │
                                  └─────────┬──────┘
                                            │ 5. Generate
                                            │    Response
                                            ▼
                                  ┌─────────────────┐
                                  │   Google AI     │
                                  │  Chat Model     │
                                  └─────────────────┘
```

### 6.3 Session Management Flow

```
User ─┐
      │ 1. Start New Session
      ▼
┌─────────────┐  2. Create Session ┌─────────────────┐
│  Streamlit  │───────────────────▶│   DB Manager    │
│     UI      │                    │                 │
└─────────────┘                    └─────────┬───────┘
      ▲                                      │ 3. Generate
      │ 5. Display Session List              │    Session ID
      │                                      ▼
      │                            ┌─────────────────┐
      │                            │   SQLite DB     │
      │                            │  Sessions Table │
      │                            └─────────┬───────┘
      │                                      │ 4. Return
      │                                      │ Session Data
      │                            ┌─────────▼───────┐
      └────────────────────────────│   DB Manager    │
                                   │   (continued)   │
                                   └─────────────────┘
```

---

## 7. Deployment View

### 7.1 Development Environment

```
┌─────────────────────────────────────────────┐
│            Developer Machine                │
├─────────────────────────────────────────────┤
│  ┌─────────────┐ ┌─────────────────────┐    │
│  │ Streamlit   │ │   Python App        │    │
│  │   :8501     │ │                     │    │
│  └─────────────┘ └─────────────────────┘    │
├─────────────────────────────────────────────┤
│  ┌─────────────┐ ┌─────────────────────┐    │
│  │   Redis     │ │     SQLite          │    │
│  │  :6379      │ │   (local file)      │    │
│  └─────────────┘ └─────────────────────┘    │
└─────────────────────────────────────────────┘
                    │
                    ▼ HTTPS
┌─────────────────────────────────────────────┐
│           Google AI Services               │
└─────────────────────────────────────────────┘
```

### 7.2 Production Environment

```
┌─────────────────────────────────────────────┐
│              Docker Container               │
├─────────────────────────────────────────────┤
│  ┌─────────────┐ ┌─────────────────────┐    │
│  │ Streamlit   │ │   Python App        │    │
│  │   :8501     │ │                     │    │
│  └─────────────┘ └─────────────────────┘    │
└─────────────────────────────────────────────┘
                    │
        ┌───────────┼───────────┐
        │           │           │
        ▼           ▼           ▼
┌─────────────┐ ┌─────────┐ ┌─────────────┐
│   Redis     │ │ Volume  │ │  Google AI  │
│  (External) │ │ (SQLite)│ │   Services  │
└─────────────┘ └─────────┘ └─────────────┘
```

### 7.3 Infrastructure Components

| Component | Technology | Purpose | Scaling |
|-----------|------------|---------|---------|
| **Application Server** | Streamlit | Web interface | Horizontal |
| **Vector Database** | Redis | Vector storage | Vertical/Horizontal |
| **Metadata Database** | SQLite | Session data | File-based |
| **AI Services** | Google Cloud | ML processing | Managed |
| **Storage** | Local/Cloud | File uploads | Vertical |

---

## 8. Cross-cutting Concepts

### 8.1 Security

**Authentication & Authorization:**
- API key management for Google AI services
- Environment variable protection
- No user authentication (single-user system)

**Data Protection:**
- PDF files temporarily stored and deleted
- Vector embeddings anonymized
- Chat history stored locally

### 8.2 Configuration Management

```python
# settings.py pattern
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")  # Required
```

**Configuration Sources:**
1. Environment variables (primary)
2. .env file (development)
3. Default values (fallback)

### 8.3 Error Handling

**Strategy:** Graceful degradation with user feedback

**Implementation:**
- Try-catch blocks around external API calls
- Streamlit error display for user feedback
- Logging for debugging and monitoring

### 8.4 Logging and Monitoring

**Logging Levels:**
- INFO: Normal operations, document processing
- WARN: Recoverable errors, API rate limits
- ERROR: System failures, configuration issues

**Monitoring Points:**
- Document processing time
- Query response time
- API call success rates
- Vector storage utilization

### 8.5 Testing Strategy

**Unit Tests:**
- Core business logic (RAG processor, DB manager)
- Configuration validation
- Utility functions

**Integration Tests:**
- Redis connectivity
- Google AI API integration
- End-to-end document processing

**Manual Testing:**
- UI functionality
- User experience flows
- Error scenarios

---

## 9. Architectural Decisions

### 9.1 ADR-001: Vector Database Selection

**Status:** Accepted  
**Date:** 2025-08-16

**Context:** Need vector storage for similarity search

**Decision:** Use Redis with vector similarity search

**Rationale:**
- Native vector operations
- High performance
- Familiar operations model
- Good LangChain integration

**Consequences:**
- Additional Redis deployment requirement
- Memory-intensive for large datasets
- Limited advanced vector operations

### 9.2 ADR-002: UI Framework Selection

**Status:** Accepted  
**Date:** 2025-08-16

**Context:** Need rapid UI development for MVP

**Decision:** Use Streamlit for web interface

**Rationale:**
- Built-in chat components
- Rapid development
- Python-native
- Good for data applications

**Consequences:**
- Limited customization options
- Single-page application constraints
- Python deployment requirement

### 9.3 ADR-003: Session Storage Architecture

**Status:** Accepted  
**Date:** 2025-08-16

**Context:** Need persistent chat sessions

**Decision:** SQLite for session metadata, Redis for vectors

**Rationale:**
- Separate concerns (metadata vs. vectors)
- SQLite simplicity for structured data
- Redis optimized for vector operations

**Consequences:**
- Two storage systems to manage
- Potential consistency challenges
- Backup complexity

### 9.4 ADR-004: LLM Provider Selection

**Status:** Accepted  
**Date:** 2025-08-16

**Context:** Need embeddings and chat completion

**Decision:** Google AI (Gemini) for both embedding and chat

**Rationale:**
- Single provider simplicity
- Competitive performance
- Good LangChain integration
- Cost-effective

**Consequences:**
- Vendor lock-in
- API rate limiting
- Internet dependency

---

## 10. Quality Requirements

### 10.1 Performance Requirements

| Metric | Target | Measurement |
|--------|---------|-------------|
| **Document Processing** | < 30 seconds per MB | Processing time |
| **Query Response** | < 3 seconds | End-to-end latency |
| **Vector Search** | < 500ms | Redis query time |
| **Concurrent Users** | 10 users | Load testing |

### 10.2 Scalability Requirements

| Dimension | Target | Strategy |
|-----------|---------|----------|
| **Documents** | 100 documents | Separate Redis indices |
| **Vector Storage** | 1GB vectors | Redis memory optimization |
| **Chat History** | 10,000 messages | SQLite pagination |
| **Users** | 10 concurrent | Stateless design |

### 10.3 Reliability Requirements

| Aspect | Requirement | Implementation |
|--------|-------------|----------------|
| **Availability** | 99% uptime | Graceful error handling |
| **Data Integrity** | No data loss | Transactional operations |
| **Error Recovery** | Auto-retry | Exponential backoff |
| **Backup** | Daily backups | Volume snapshots |

### 10.4 Security Requirements

| Category | Requirement | Implementation |
|----------|-------------|----------------|
| **API Security** | Secure key storage | Environment variables |
| **Data Privacy** | Local processing | No external data sharing |
| **Input Validation** | File type checking | Extension validation |
| **Error Information** | No sensitive data exposure | Generic error messages |

### 10.5 Usability Requirements

| Aspect | Requirement | Measurement |
|--------|-------------|-------------|
| **Learning Curve** | < 5 minutes to first query | User testing |
| **Interface** | Intuitive chat interface | UI/UX review |
| **Feedback** | Clear processing status | Progress indicators |
| **Error Messages** | User-friendly descriptions | Error text review |

---

## 11. Risks and Technical Debts

### 11.1 Technical Risks

| Risk | Probability | Impact | Mitigation |
|------|------------|---------|------------|
| **Google AI API Rate Limits** | High | Medium | Implement retry logic, usage monitoring |
| **Redis Memory Exhaustion** | Medium | High | Memory monitoring, data cleanup policies |
| **Large File Processing** | Medium | Medium | File size limits, streaming processing |
| **Concurrent User Conflicts** | Low | Medium | Session isolation, stateless design |

### 11.2 Business Risks

| Risk | Probability | Impact | Mitigation |
|------|------------|---------|------------|
| **API Cost Escalation** | Medium | High | Usage monitoring, cost alerts |
| **Vendor Lock-in** | High | Medium | Abstract AI service interfaces |
| **Data Privacy Concerns** | Low | High | Local processing, clear data policies |
| **Performance Degradation** | Medium | Medium | Performance monitoring, optimization |

### 11.3 Technical Debt

| Debt | Priority | Description | Resolution Plan |
|------|----------|-------------|----------------|
| **Import Path Issues** | High | Relative imports need fixing | Refactor to absolute imports |
| **Error Handling** | Medium | Inconsistent error handling patterns | Standardize error handling |
| **Code Style** | Low | PEP 8 violations | Automated formatting |
| **Test Coverage** | Medium | Limited test coverage | Expand test suite |

### 11.4 Monitoring and Alerting

**Key Metrics to Monitor:**
- API response times and error rates
- Redis memory usage and connection counts
- Document processing queue length
- User session activity

**Alert Thresholds:**
- API error rate > 5%
- Redis memory usage > 80%
- Query response time > 5 seconds
- Processing time > 60 seconds

---

## 12. Glossary

| Term | Definition |
|------|------------|
| **RAG** | Retrieval-Augmented Generation - AI pattern combining information retrieval with text generation |
| **Vector Embedding** | Numerical representation of text that captures semantic meaning |
| **Similarity Search** | Finding documents/text most similar to a query using vector mathematics |
| **LangChain** | Python framework for building applications with large language models |
| **Streamlit** | Python framework for building data applications with web interfaces |
| **Redis** | In-memory data structure store used here for vector storage |
| **SQLite** | Lightweight, serverless database for structured data |
| **Gemini** | Google's large language model for text generation and embeddings |
| **Session** | Conversation thread between user and system |
| **Index** | Vector storage namespace, typically one per document |
| **Chunk** | Text segment created by splitting larger documents for processing |

---

**Document Information:**
- **Authors:** Development Team
- **Version:** 1.0
- **Last Updated:** August 16, 2025
- **Next Review:** September 16, 2025

---

*This document follows the [arc42 template](https://arc42.org) for architecture documentation.*
