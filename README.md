# Fintech AI Assistance

A capstone implementation scaffold for a document-grounded enterprise assistant. It uses a shared ingestion/retrieval foundation and provides separate orchestration entry points for LangGraph, CrewAI and Agno. A read-only MCP server exposes knowledge search.

## 1. Business objective

Help employees find trusted information in internal HR and IT policies, summarize procedures, and access approved knowledge tools. The included documents are synthetic examples for development only; replace them with authorized organizational documents before real use.

## 2. Architecture

1. PDF/DOCX/TXT/Markdown ingestion (`src/ingestion/loader.py`)
2. Overlapping character chunking with source and access-group metadata
3. OpenAI embeddings and persistent Chroma vector store
4. Shared retrieval and grounded answer generation (`src/retrieval/rag.py`)
5. Three orchestration implementations (`src/implementations/`)
6. MCP tool server (`src/mcp/server.py`)
7. FastAPI endpoint (`src/api/main.py`)
8. Guardrail baseline (`src/guardrails/policies.py`)

## 3. Setup (Windows CMD)

Use Python 3.12 for the supported dependency set. Python 3.13 and newer cannot install all optional CrewAI versions declared by this starter.

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and set `OPENAI_API_KEY`. Set a strong random `APP_API_KEY`. Never commit `.env`.
No API keys are included; `.env.example` contains blank placeholders. A model provider key is needed locally to index documents and answer questions.

## 4. Index sample documents

```bat
python ingest.py
```

The sample knowledge base contains synthetic employee leave, phishing-reporting and restricted-system access policies. `access_management_sop.md` is marked `ACCESS_GROUP: it`; other sample documents are available to all roles.

To append documents from another directory, pass its path:

```bat
python ingest.py data\document
```

Ingestion appends to the existing Chroma collection. Re-running it for the same files can create duplicate chunks.

## 5. Run the API

```bat
uvicorn src.api.main:app --reload
```

Open `http://127.0.0.1:8000/` for the assistant chat interface or
`http://127.0.0.1:8000/docs` for the interactive API documentation.

The chat interface lets you choose an application role and optionally enter
the API key configured in `APP_API_KEY`. The key is sent to the local API in
the request header and is not saved by the page. Example API request:

```json
{"question":"How many days of annual leave are provided?","role":"employee"}
```

Send `x-api-key` with the value configured in `APP_API_KEY`.

## 6. Framework entry points

- LangGraph CLI: `python -m src.implementations.langgraph.run "your question" --role employee`
- CrewAI CLI: `python -m src.implementations.crewai.run "your question" --role employee`
- Agno CLI: `python -m src.implementations.agno.team "your question" --role employee`

The implementations use separate virtual environments so their MCP and framework dependencies can be installed compatibly. See the project guide for environment responsibilities and details.

## 7. MCP

The read-only `search_enterprise_knowledge` MCP tool is used by the Agno implementation. Agno starts the server over stdio using the CrewAI environment, which keeps the MCP server SDK version separate from Agno's MCP client SDK.

## 8. Guardrails and security limitations

Implemented baseline: request length/empty checks, role allow-list, API-key check, retrieval filtering by `access_group`, grounded-answer system instruction, and source list. This is not production-grade identity or authorization. A real deployment must derive roles from verified identity claims, enforce document ACLs at ingestion and retrieval, defend against prompt injection, scan outputs, audit tool calls, rate-limit requests, and require human approval for consequential write actions. Do not expose sensitive documents until those controls are implemented and tested.

## 9. Evaluation

Starter questions are in `src/evaluation/questions.json`. Evaluate retrieval relevance, context precision/recall, answer faithfulness, answer relevance, citation correctness, latency, cost, tool success, and unauthorized-access rejection. Run the same questions and settings against all three implementations. Do not invent scores; record only executed results.

## 10. Verification status

This is a capstone prototype, not a production-ready security platform. The three framework CLIs and nine manual comparison runs have been exercised. The latest core test run completed with 9 passing tests; `pip check` was clean in the core environment. The manual results and evaluation limitations are recorded in `reports/framework_comparison.md`.

## 11. Project documentation

See [`docs/PROJECT_DOCUMENTATION.md`](docs/PROJECT_DOCUMENTATION.md) for the stage-by-stage system guide, setup, operation, evaluation, and security notes. Additional focused documents cover [architecture](docs/ARCHITECTURE.md), [security](docs/SECURITY.md), [evaluation](docs/EVALUATION.md), and the [demo script](docs/DEMO_SCRIPT.md).

For publishing or cloning the project without committing secrets, local vector data, or internal documents, follow [`docs/GITHUB_SETUP.md`](docs/GITHUB_SETUP.md).
