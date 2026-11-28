# System Architecture
## Fintech AI Assistance

### 1. Project Overview
This project provides an enterprise knowledge assistant that answers questions using organizational documents. It uses Retrieval-Augmented Generation (RAG), role-based document access, and three independently implemented agent frameworks.

### 2. High-Level Architecture

The system consists of these layers:

1. **Document ingestion:** Loads supported organizational documents, including PDF, DOCX, TXT, CSV, and Markdown where supported by the configured loader.
2. **Document processing:** Extracts text and prepares document chunks and metadata.
3. **Vector storage:** Stores document embeddings and metadata in ChromaDB.
4. **Retrieval:** Searches relevant document chunks using semantic similarity and access-control metadata filters.
5. **Knowledge assistant:** Builds grounded answers using retrieved organizational information.
6. **Agent orchestration:** Provides three implementations using LangGraph, CrewAI, and Agno.
7. **MCP integration:** Exposes enterprise knowledge search through a read-only MCP tool.
8. **Guardrails:** Applies input validation and role-based retrieval restrictions.

### 3. Framework Implementations

- **LangGraph:** Implements the knowledge assistant using LangGraph orchestration.
- **CrewAI:** Implements the assistant using CrewAI agents and task orchestration.
- **Agno:** Implements the assistant using Agno agents and MCP tools.

All three implementations use the shared retrieval and knowledge layer.

### 4. Retrieval and Access Control

The retrieval layer uses ChromaDB similarity search with metadata filtering.

Supported application roles:
- employee
- hr
- it
- admin

Documents are associated with access-group metadata. Retrieval permits documents marked for all users and documents matching the requested role.

The employee-role evaluation verified that IT-only approval information was not returned in the tested restricted-access query.

### 5. MCP Integration

The MCP server exposes a read-only enterprise knowledge search tool.

The server uses the MCP FastMCP implementation and is launched as a separate process using standard input/output transport. Agent implementations connect to it through MCP clients.

The project keeps MCP server and client dependency versions separated where required by framework compatibility.

### 6. Data Flow

1. An administrator places organizational documents in the configured data directory.
2. The ingestion process extracts and chunks document content.
3. Embeddings and metadata are stored in ChromaDB.
4. A user submits a question with an application role.
5. The retrieval layer applies the role-based metadata filter.
6. Relevant chunks are passed to the knowledge assistant.
7. The selected agent framework generates a grounded response.
8. The response and available source references are returned to the user.

### 7. Main Project Components

- `ingest.py` — document ingestion entry point.
- `src/ingestion/` — document loading and processing.
- `src/retrieval/` — vector storage and RAG functionality.
- `src/guardrails/` — input and access policies.
- `src/mcp/` — MCP server.
- `src/implementations/langgraph/` — LangGraph implementation.
- `src/implementations/crewai/` — CrewAI implementation.
- `src/implementations/agno/` — Agno implementation.
- `src/evaluation/` — evaluation questions and comparison runner.
- `tests/` — automated tests.

### 8. Architecture Limitations

The current implementation is a capstone prototype. Production deployment would require authenticated identity propagation, stronger authorization enforcement, audit logging, monitoring, secure secrets management, and deployment hardening.
