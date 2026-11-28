# Local documents

Place approved documents here for local ingestion. Files in this folder are excluded from Git by the project `.gitignore`; do not commit internal, confidential, or customer data.

To index this folder locally:

```powershell
.\.venv\Scripts\python.exe ingest.py data\document
```

Ingestion sends document text to the configured embedding provider. Confirm the documents are approved for that provider before running it.
