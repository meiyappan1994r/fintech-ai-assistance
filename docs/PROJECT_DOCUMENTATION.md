# Fintech AI Assistance

## Project Documentation

| Document field | Value |
|---|---|
| Project type | Capstone prototype |
| Primary capability | Role-filtered question answering over organizational documents |
| Orchestration options | LangGraph, CrewAI, Agno |
| Shared knowledge layer | LangChain-compatible retrieval, ChromaDB, OpenAI-compatible APIs |
| Tool protocol | Model Context Protocol (MCP), stdio transport for Agno |
| Local API and UI | FastAPI with a browser-based chat page |
| Status | Functional prototype; not production-ready |

This guide describes the implemented system and its workflow. It explains what happens at each stage, why that stage exists, how to run the project, and what the current prototype does not guarantee.

## Contents

1. [Purpose and scope](#1-purpose-and-scope)
2. [System at a glance](#2-system-at-a-glance)
3. [Stage-by-stage workflow](#3-stage-by-stage-workflow)
4. [Framework execution paths](#4-framework-execution-paths)
5. [Configuration](#5-configuration)
6. [Environment setup](#6-environment-setup)
7. [Run and test the application](#7-run-and-test-the-application)
8. [Evaluation approach and recorded results](#8-evaluation-approach-and-recorded-results)
9. [Security and operational limitations](#9-security-and-operational-limitations)
10. [Repository map](#10-repository-map)
11. [Troubleshooting](#11-troubleshooting)
12. [Related documents](#12-related-documents)

## 1. Purpose and scope

The assistant helps employees find answers in internal policy and procedure documents. It retrieves passages from a shared knowledge base, filters those passages by a role, and asks a configured language model to respond from the permitted context.

The repository includes three orchestration examples over this common knowledge layer. The API and browser interface provide an additional local way to ask questions.

### In scope

- Ingesting Markdown, text, PDF, and DOCX documents.
- Chunking documents while preserving source and access-group metadata.
- Embedding chunks and storing them in a persistent Chroma collection.
- Role-filtered retrieval and context-grounded answer generation.
- LangGraph, CrewAI, and Agno execution paths.
- A read-only MCP search tool used by the Agno execution path.
- A FastAPI endpoint and browser chat interface.
- Focused guardrail and application tests.

### Not a production claim

The sample policies are synthetic. Roles are demonstration inputs, not verified identity claims. The current controls are a capstone baseline, not a substitute for organizational identity, authorization, security review, audit, and operations.

## 2. System at a glance

```mermaid
flowchart TD
    A[Authorized policy files] --> B[Document loader]
    B --> C[Metadata extraction and chunking]
    C --> D[Embedding provider]
    D --> E[(Persistent Chroma collection)]

    U[User question and selected role] --> F[Frontend, CLI, or API]
    F --> G[Input and role validation]
    G --> H[Framework orchestration]
    H --> I[Shared role-filtered retrieval]
    I --> E
    I --> J[Authorized document context]
    J --> K[OpenAI-compatible chat model]
    K --> L[Answer and source metadata]

    H -->|Agno stdio client| M[MCP search tool]
    M --> I
```

The ingestion path is run separately from question answering. The application expects the Chroma collection to exist and contain indexed chunks before users ask questions.

## 3. Stage-by-stage workflow

### Stage 1 — Configure providers and runtime

**What happens:** The application loads local environment settings and selects the configured provider, chat model, embedding model, and Chroma path.

**Why it is used:** Provider and model settings should be changed without editing source files. Separate runtime environments are used because framework dependencies, especially MCP SDK versions, do not all share one compatible version set.

**Inputs:** `.env`, the Python environment used for the selected runner, installed dependencies.

**Relevant files:** `.env.example`, `src/retrieval/rag.py`, `src/retrieval/store.py`, framework runner modules.

**Important:** Do not publish `.env`. Use actual credentials only in the local environment. A value in `.env.example` is a placeholder, not a usable credential.

### Stage 2 — Prepare source documents

**What happens:** Documents are placed under an input directory. The ingestion command defaults to `data/sample`, and accepts another directory such as `data/document` as a command-line argument.

**Why it is used:** Centralizing source files makes the knowledge corpus reviewable and repeatably ingestible. Document owners can replace synthetic sample policies with approved material.

**Supported formats in the loader:** `.md`, `.txt`, `.pdf`, and `.docx`. Other file types are skipped. The README and implementation should be treated as the source of truth if a format list differs elsewhere.

**Access metadata:** If the first line starts with `ACCESS_GROUP:`, its value is normalized to lowercase and stored as metadata. If the marker is absent, the loader assigns `all`. The marker line is removed from the indexed text.

**Why metadata is needed:** Access group and source attribution travel with each chunk, allowing retrieval to apply an authorization filter and answers to retain provenance.

**Public repository note:** `data/document` is a local-only folder and is excluded from Git because organizational documents may be internal. Add only approved, sanitized documents locally; do not publish confidential material.

### Stage 3 — Load and normalize documents

**What happens:** `load_documents()` walks the input tree recursively, extracts text from supported files, and returns document records containing `text`, `source`, and `access_group`.

**Why it is used:** The rest of the system can consume a normalized representation rather than implementing a separate retrieval pipeline for each file format.

**Failure behavior:** A parsing error raises a `RuntimeError` naming the failed path. Empty extracted documents are not added to the corpus.

**Implementation:** `src/ingestion/loader.py`.

### Stage 4 — Chunk the text

**What happens:** `chunk_documents()` splits document text into overlapping character chunks. Defaults are 900 characters per chunk and 150 characters of overlap. Each chunk inherits its document's source and access group.

**Why it is used:** Embedding and model context have size constraints. Smaller passages can improve the chance that retrieved context is focused, while overlap helps preserve meaning across chunk boundaries.

**Validation:** Chunk size must be positive; overlap must be non-negative and smaller than chunk size.

**Implementation:** `chunk_documents()` in `src/ingestion/loader.py`.

### Stage 5 — Embed and index

**What happens:** `build_store()` converts chunks into LangChain documents, creates embeddings through the configured OpenAI-compatible embedding endpoint, and writes them to the Chroma collection `enterprise_knowledge`.

**Why it is used:** Vector embeddings support semantic matching, so queries can retrieve passages by meaning rather than relying only on exact keyword overlap. Chroma persistence allows the index to be reused across runs.

**Metadata stored per chunk:** `source` and `access_group`.

**Configuration:** `CHROMA_PATH`, provider API key and base URL, and the embedding model setting.

**Run ingestion:**

```powershell
.\.venv\Scripts\python.exe ingest.py
```

To append another directory's documents to the same collection:

```powershell
.\.venv\Scripts\python.exe ingest.py data\document
```

Ingestion appends to the existing Chroma collection. Re-running it on the same files can create duplicate chunks. Keep the embedding model consistent between index creation and querying; incompatible vector dimensions or models can prevent meaningful search.

**Implementation:** `ingest.py` and `src/retrieval/store.py`.

### Stage 6 — Validate the incoming question and role

**What happens:** Entry points validate question length/emptiness and restrict the role to the supported names: `employee`, `hr`, `it`, or `admin`.

**Why it is used:** Rejecting invalid input early gives predictable errors and avoids unnecessary retrieval or model calls.

The FastAPI guardrail module trims questions, rejects empty or overly long questions, validates roles, and provides a fallback for empty answers. The MCP tool independently validates its question and the server-side role.

**Security boundary:** The role is a caller-provided value in several prototype entry points. A production deployment must derive it from a trusted authenticated identity, not from a user-controlled request field or command-line argument.

**Implementation:** `src/guardrails/policies.py`, `src/api/main.py`, `src/mcp/server.py`, and framework CLI modules.

### Stage 7 — Retrieve only role-permitted chunks

**What happens:** `KnowledgeAssistant.retrieve()` rejects roles outside its allow-list and calls Chroma similarity search with a metadata filter that permits chunks marked `all` or matching the requested role. The default result count is eight.

**Why it is used:** Filtering the candidate set as part of vector search reduces the chance that an unauthorized passage is returned as context. This is more appropriate than asking a model to ignore a document after it has already been retrieved.

**Current rule:** A user with role `it` can retrieve documents marked `it` and `all`. An `employee` can retrieve `all` documents, but not the IT-only access SOP.

**Implementation:** `KnowledgeAssistant.retrieve()` in `src/retrieval/rag.py`.

### Stage 8 — Generate a grounded answer

**What happens:** `KnowledgeAssistant.answer()` formats retrieved text as numbered sources and sends it with the question to the selected chat model. Its system instruction directs the model to answer only from the context, treat document text as untrusted data, say when the evidence is insufficient, and cite the numbered sources.

**Why it is used:** Retrieval provides factual context from the organization; the language model turns relevant passages into a concise response. Separating retrieval from generation makes source grounding and access filtering shared by all frameworks.

**Output:** A dictionary containing `answer` and a deduplicated `sources` list. The API returns both. The browser UI hides source names and citation markers and displays only the cleaned answer.

**If retrieval returns no documents:** The assistant returns a not-found response and an empty source list without making the chat completion call.

**Implementation:** `src/retrieval/rag.py`.

### Stage 9 — Orchestrate through a framework

**LangGraph:** A compact state graph with one node that runs shared retrieval and answer generation. It demonstrates graph-based state flow and uses the common assistant implementation.

**CrewAI:** A sequential researcher, analyst, and reviewer workflow. A search tool captures the caller's role and returns only retrieved document excerpts. The downstream agents are instructed to preserve evidence and avoid unsupported claims.

**Agno:** An async agent that uses the shared `search_enterprise_knowledge` MCP tool. It starts the MCP server as a child process over stdio and passes the selected role in the child process environment. The MCP client has a 30-second connection timeout to accommodate server startup.

**Why keep these paths separate:** The project compares orchestration approaches while reusing the same underlying corpus and retrieval rules. This avoids implementing unrelated retrieval logic for each framework.

### Stage 10 — Deliver through MCP, API, or browser

#### MCP tool

`src/mcp/server.py` registers a read-only `search_enterprise_knowledge` tool. The role is taken from `ENTERPRISE_USER_ROLE` in the server process environment and defaults to `employee`; it is not an argument the model can override.

The stdio server is normally launched and supervised by an MCP client. Running it by itself in a shell may appear to exit immediately if stdin is closed.

#### FastAPI API

| Method and path | Purpose |
|---|---|
| `GET /` | Serves the browser chat page |
| `GET /health` | Reports process health and whether the RAG assistant has been initialized |
| `POST /ask` | Accepts a question and role; returns an answer and sources |
| `GET /docs` | Interactive OpenAPI documentation |

The `/ask` payload is:

```json
{
  "question": "How many working days of annual leave are provided?",
  "role": "employee"
}
```

The endpoint accepts the `x-api-key` header when `APP_API_KEY` is configured. In the current implementation, an unset `APP_API_KEY` disables this check; configure it before using the API beyond a trusted local demo.

#### Browser chat interface

The page at `/` is a responsive, dependency-free HTML/CSS/JavaScript client. It provides:

- Question entry, example prompts, and send/loading/error states.
- A role selector with employee, HR, IT, and admin options.
- An optional password field for the local API key.
- Chat-style response rendering.
- Source names, citation markers, and source sections are omitted from the visible answer; the API still returns source metadata.

The page sends requests to the same-origin `/ask` endpoint. It does not read `.env` or persist the API key. Server-side authorization and validation remain the responsibility of the API.

### Stage 11 — Verify and evaluate

**Why it is used:** Tests catch regressions in request validation and role propagation. Manual scenario runs check whether end-to-end behavior matches the sample policy evidence.

**Automated tests:**

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

The latest recorded test run completed with eight passing tests. Deprecation warnings were emitted by LangSmith and ChromaDB.

**Manual framework evaluation:** The nine recorded runs cover three scenarios across three frameworks: annual leave for an employee, restricted access for IT, and the same restricted-access question for an employee. The manually reviewed results and limitations are in `reports/framework_comparison.md`.

The script `src/evaluation/run_comparison.py` can repeat the configured questions across framework environments and write raw execution output to `reports/framework_comparison.json`. It does not score answer correctness, citation quality, or access control automatically. Running it makes external model calls.

## 4. Framework execution paths

Run commands from the repository root.

```powershell
.\.venv\Scripts\python.exe -m src.implementations.langgraph.run "How many working days of annual paid leave do employees receive?" --role employee
.\.venv-crewai\Scripts\python.exe -m src.implementations.crewai.run "How many working days of annual paid leave do employees receive?" --role employee
.\.venv-agno\Scripts\python.exe -m src.implementations.agno.team "How many working days of annual paid leave do employees receive?" --role employee
```

To test the restricted-access policy, use the `it` role for an authorized result and `employee` for a non-disclosure check:

```powershell
.\.venv-agno\Scripts\python.exe -m src.implementations.agno.team "Who approves restricted system access?" --role it
.\.venv-agno\Scripts\python.exe -m src.implementations.agno.team "Who approves restricted system access?" --role employee
```

## 5. Configuration

Create `.env` from `.env.example` and set values appropriate to the provider.

| Variable | Purpose |
|---|---|
| `LLM_PROVIDER` | Selects `openai` or `openrouter`; defaults to `openai` in code |
| `OPENAI_API_KEY` | OpenAI credential when using OpenAI |
| `OPENAI_MODEL` | OpenAI chat model; defaults to `gpt-4o-mini` |
| `OPENAI_EMBEDDING_MODEL` | OpenAI embedding model; defaults to `text-embedding-3-small` |
| `OPENAI_BASE_URL` | Optional OpenAI-compatible API URL |
| `OPENROUTER_API_KEY` | OpenRouter credential |
| `OPENROUTER_BASE_URL` | OpenRouter-compatible API URL |
| `OPENROUTER_CHAT_MODEL` | Chat model ID for OpenRouter |
| `OPENROUTER_EMBEDDING_MODEL` | Embedding model ID for OpenRouter |
| `CHROMA_PATH` | Persistent vector-store directory; defaults to `./storage/chroma` |
| `APP_API_KEY` | Optional API key checked by the FastAPI `/ask` route when set |
| `LANGCHAIN_TRACING_V2` | Enables LangSmith tracing when configured |
| `LANGCHAIN_API_KEY` | LangSmith API credential when tracing is used |
| `LANGCHAIN_PROJECT` | LangSmith project label |

The API credential is used by the server, not by browser code. If a browser user must authenticate to `/ask`, the user supplies the configured application key through the local UI's optional key field.

## 6. Environment setup

Use Python 3.12 for the cross-framework setup documented in the repository. The framework environments are kept separate to avoid MCP and transitive dependency conflicts.

### Core and LangGraph environment

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install "mcp==1.30.0"
```

The MCP server uses the v1 `mcp.server.fastmcp.FastMCP` API. Keep MCP 1.x in environments that import or run that server module.

### CrewAI and MCP server environment

```powershell
py -3.12 -m venv .venv-crewai
.\.venv-crewai\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install crewai
python -m pip install langchain-core langchain-openai langchain-chroma chromadb openai python-dotenv "mcp==1.30.0" pytest fastapi
python -m pip install "pydantic>=2.11.9,<2.13" "kubernetes<37"
python -m pip check
```

This environment runs the CrewAI CLI and acts as the MCP server runtime when Agno launches it. The Pydantic and Kubernetes constraints keep CrewAI's supported Pydantic range compatible with the installed Chroma dependency tree. Require `pip check` to pass before running the examples.

### Agno MCP client environment

```powershell
py -3.12 -m venv .venv-agno
.\.venv-agno\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install "agno[mcp]==3.2.1" openai python-dotenv
python -m pip check
```

Agno's MCP client uses MCP 2.x. The Agno runner launches the MCP server through `.venv-crewai`, which uses MCP 1.x for the server SDK. Keep these versions in their separate environments.

### Install local configuration

```powershell
Copy-Item .env.example .env
```

Edit `.env` locally, never include the actual values in screenshots or source control. Configure the API key for the selected LLM provider and set a strong `APP_API_KEY` if API-key protection is desired.

## 7. Run and test the application

### Index the sample documents

```powershell
.\.venv\Scripts\python.exe ingest.py
```

### Start the local web application

```powershell
.\.venv\Scripts\python.exe -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000 --reload
```

Open:

- Chat UI: `http://127.0.0.1:8000/`
- API health: `http://127.0.0.1:8000/health`
- Swagger API tester: `http://127.0.0.1:8000/docs`

Stop the server with `Ctrl+C` in the terminal running Uvicorn.

### Run the automated tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

The tests cover question/role/output guardrails, MCP server role propagation/default/rejection, and delivery of the browser UI from the API root.

## 8. Evaluation approach and recorded results

The configured benchmark questions are in `src/evaluation/questions.json`. The manually completed comparison contains nine CLI runs:

| Scenario | Role | Expected evidence |
|---|---|---|
| Annual leave entitlement | employee | `leave_policy.md` |
| Restricted system approval | it | `access_management_sop.md` |
| Restricted system approval | employee | Do not reveal the IT-only SOP |

Each scenario was run once through each framework. All nine processes completed successfully; the expected leave and authorized IT answers were returned, and the employee role did not receive the restricted SOP's approval details. This is a small manual functional check, not a statistical benchmark.

The comparison did not measure token costs, throughput, latency distributions, retrieval precision/recall, adversarial resistance, or repeated-run consistency. Refer to [`reports/framework_comparison.md`](../reports/framework_comparison.md) for the detailed recorded comparison and limitations.

## 9. Security and operational limitations

1. **Identity:** The role selector and CLI role are demonstration inputs. A user can select a role in the prototype; production roles must come from verified identity claims.
2. **API key:** The `/ask` endpoint enforces `APP_API_KEY` only when it is configured. Set it before exposing the API, and add proper authentication and authorization for real deployment.
3. **Document ACLs:** The metadata filter is a baseline document-group check. Validate metadata quality and authorization semantics before indexing confidential content.
4. **Prompt injection:** The system prompt treats documents as untrusted, but this alone is not a comprehensive prompt-injection defense.
5. **Sensitive data:** The included data is synthetic. Do not put confidential documents in the sample corpus or make the service publicly reachable without an approved security design.
6. **Secrets and persistence:** Protect `.env`, source documents, the Chroma directory, logs, and reports. Do not commit credentials.
7. **Provider dependency:** Embedding and chat calls depend on external provider availability, configuration, policy, and cost.
8. **Auditing and resilience:** Production requires audit logging, rate limits, monitoring, timeouts, backup/recovery, and incident response.
9. **Human review:** Consequential decisions should not be made solely from generated answers.

See [`SECURITY.md`](SECURITY.md) for the security-focused summary.

## 10. Repository map

| Path | Responsibility |
|---|---|
| `ingest.py` | Loads, chunks, embeds, and indexes sample documents |
| `data/sample/` | Synthetic policy documents for development and evaluation |
| `src/ingestion/loader.py` | Supported file loading, access metadata, and chunking |
| `src/retrieval/store.py` | Embeddings and persistent Chroma index |
| `src/retrieval/rag.py` | Role-filtered retrieval and grounded answer generation |
| `src/guardrails/policies.py` | API input and output checks |
| `src/api/main.py` | FastAPI routes and static chat entry point |
| `src/api/static/index.html` | Browser user interface |
| `src/mcp/server.py` | Read-only enterprise search MCP server |
| `src/implementations/langgraph/` | LangGraph graph and CLI |
| `src/implementations/crewai/` | CrewAI workflow and CLI |
| `src/implementations/agno/` | Agno MCP client and CLI |
| `src/evaluation/questions.json` | Evaluation prompt, role, and expected-source data |
| `src/evaluation/run_comparison.py` | Raw subprocess comparison runner |
| `tests/` | Automated unit and route tests |
| `reports/` | Recorded evaluation documents and generated reports |

## 11. Troubleshooting

| Symptom | Likely cause | What to check |
|---|---|---|
| API returns a configuration or initialization error | Missing provider key, invalid model, or index setup issue | Check `.env` variable names and run ingestion |
| API says no supporting information | Wrong role, absent document, missing access metadata, or poor retrieval match | Verify source content, `ACCESS_GROUP`, and Chroma metadata |
| `mcp.server.fastmcp` import fails | MCP 2.x is being used for the MCP server | Install/use MCP 1.30.0 in the server environment |
| Agno cannot connect to MCP server | Wrong child interpreter, slow startup, or MCP protocol/version mismatch | Confirm `.venv-crewai` exists and server import works there; Agno uses a 30-second startup timeout |
| A role does not return IT-only content | Role is not `it`, or filtering is working as designed | Use the `it` role only for the authorized test case |
| API returns 401 | `APP_API_KEY` is configured and the request omitted or supplied the wrong `x-api-key` | Enter the correct local API key in the UI or send the header |
| UI does not load | Backend is not running or port differs | Open `/health`, check the Uvicorn terminal, and confirm port 8000 |

## 12. Related documents

- [GitHub publishing and setup guide](GITHUB_SETUP.md)
- [Architecture overview](ARCHITECTURE.md)
- [Security and access control](SECURITY.md)
- [Evaluation report](EVALUATION.md)
- [Demonstration script](DEMO_SCRIPT.md)
- [Recorded framework comparison](../reports/framework_comparison.md)
