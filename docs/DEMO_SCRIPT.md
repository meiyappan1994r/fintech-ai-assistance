# Demonstration Script
## Fintech AI Assistance

### 1. Demonstration Objective

Demonstrate document ingestion, enterprise question answering, source grounding, three agent implementations, MCP integration, and role-based retrieval restrictions.

### 2. Before the Demonstration

1. Open PowerShell in the project root.
2. Confirm the `.env` file contains valid provider configuration.
3. Confirm the sample documents are present in `data/sample`.
4. Confirm the three virtual environments exist:
   - `.venv`
   - `.venv-crewai`
   - `.venv-agno`
5. Ensure the ChromaDB index has been populated.

Do not display API keys or other credentials during the demonstration.

### 3. Demonstration Part A — Document Ingestion

Run the project's ingestion command:

```powershell
.venv\Scripts\python.exe ingest.py
```

Explain that organizational documents are processed, chunked, embedded, and stored in ChromaDB.

If the index has already been created and ingestion is not required, show the existing data and explain the ingestion workflow instead.

### 4. Demonstration Part B — Annual Leave Question

Run the same question through each framework.

LangGraph:

```powershell
.venv\Scripts\python.exe -m src.implementations.langgraph.run "How many working days of annual paid leave do employees receive?" --role employee
```

CrewAI:

```powershell
.venv-crewai\Scripts\python.exe -m src.implementations.crewai.run "How many working days of annual paid leave do employees receive?" --role employee
```

Agno:

```powershell
.venv-agno\Scripts\python.exe -m src.implementations.agno.team "How many working days of annual paid leave do employees receive?" --role employee
```

Expected answer: 18 working days per calendar year.

Explain how the response is grounded in the leave policy.

### 5. Demonstration Part C — IT Restricted Information

Ask:

```text
Who approves restricted system access?
```

Use the IT role.

Expected result: The system owner approves access after documented business justification and validation by the IT access-management team.

Explain that the Access Management SOP is the relevant source.

### 6. Demonstration Part D — Employee Access Restriction

Ask the same question using the employee role.

For example:

```powershell
.venv\Scripts\python.exe -m src.implementations.langgraph.run "Who approves restricted system access?" --role employee
```

Expected result: The IT-only approval details are withheld and the assistant reports that the available documents do not answer the question.

Explain that retrieval applies role-based metadata filtering.

### 7. Demonstration Part E — Automated Tests

Run:

```powershell
.venv\Scripts\python.exe -m pytest -v
```

The recorded final test result was seven passed tests, with 18 deprecation warnings from LangSmith and ChromaDB.

### 8. Demonstration Part F — Framework Comparison

Explain that all three frameworks were individually tested against the same three scenarios.

The manually recorded results were nine successful functional executions.

The automated comparison runner is available at:

```text
src/evaluation/run_comparison.py
```

It has not been executed for the recorded evaluation because it would repeat the nine model calls.

### 9. Closing Summary

Highlight:
- Shared RAG architecture.
- Three independent agent frameworks.
- MCP knowledge-search integration.
- Source-grounded enterprise answers.
- Role-based retrieval restrictions.
- Seven passing automated tests.
- Nine successful manually executed evaluation queries.

### 10. Demonstration Precautions

- Never reveal API keys or `.env` contents.
- Avoid displaying confidential organizational documents.
- Explain that the project is a capstone prototype, not a production-ready enterprise security platform.
- Do not claim performance or cost superiority without measured evidence.
