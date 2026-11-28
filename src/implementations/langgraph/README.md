# LangGraph implementation

This package builds a LangGraph workflow that answers a question using the shared
retrieval and grounded-answer implementation.

## Run from the project root

```powershell
python -m src.implementations.langgraph.run "How many days of annual leave are provided?"
```

Specify a document access role when needed:

```powershell
python -m src.implementations.langgraph.run "How do I report phishing?" --role employee
```

The runner loads environment variables from `.env` and expects the Chroma index
to have been created with `python ingest.py`. Configure the provider credentials,
model, and index path as described in the project-level README. Results are
printed as JSON containing the answer and source names.
