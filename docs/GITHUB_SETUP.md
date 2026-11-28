# GitHub publishing and setup

This guide covers a safe public upload and a fresh local setup. The project does not include a usable API key.

## What is and is not published

The public repository includes the application source, tests, sample data, reports, and documentation. These local-only items are excluded:

- `.env` and other local environment files.
- Python virtual environments and generated caches.
- The Chroma vector index under `storage`.
- Files placed in `data/document`. The current documents are labeled Internal and should not be published publicly.

The empty `data/document/README.md` explains how to add approved documents locally. Git does not track empty directories, so this placeholder keeps the directory in the project.

## Publish from the project directory

### 1. Review the content

Before publishing, confirm that no credentials, customer records, internal policies, or generated local data are included. `.gitignore` excludes the local files listed above. Do not override these exclusions for a public repository.

### 2. Authenticate GitHub CLI

Install Git and GitHub CLI, then authenticate in a terminal:

```powershell
gh auth login
gh auth status
```

### 3. Initialize and inspect the staged project

Run these commands from the project root:

```powershell
git init -b main
git add .
git status --short
git diff --cached --check
git check-ignore -v .env .venv\pyvenv.cfg storage\chroma\chroma.sqlite3 data\document\customer_service_sops.md
```

Check that `.env`, the virtual environment, local Chroma files, and internal documents are ignored. Review the staged file list before committing:

```powershell
git diff --cached --name-only
```

### 4. Commit the reviewed files

Set a Git author identity if one is not already configured, then make the first commit:

```powershell
git config user.name "<YOUR_GITHUB_USERNAME>"
git config user.email "<YOUR_GITHUB_USERNAME>@users.noreply.github.com"
git commit -m "Publish Fintech AI Assistance project"
```

### 5. Create and push the public repository

The following command creates `fintech-ai-assistance` as a public repository and pushes the current `main` branch:

```powershell
gh repo create fintech-ai-assistance --public --source . --remote origin --push
```

Open the repository:

```powershell
gh repo view --web
```

## Clone and run without committing an API key

### 1. Clone the project

```powershell
git clone https://github.com/<YOUR_GITHUB_USERNAME>/fintech-ai-assistance.git
cd fintech-ai-assistance
```

### 2. Create the Python environment

Use Python 3.12 for the framework dependency set:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

### 3. Configure credentials locally

Edit `.env` on your computer and set the model provider key. For API access control, also set a strong `APP_API_KEY`. The key stays in the ignored `.env` file and must never be committed or pasted into GitHub.

The web page can start without a provider key, but question answering and document embedding require a configured provider. No key is included in this repository.

### 4. Index the included sample documents

```powershell
python ingest.py
```

This creates a local Chroma index under `storage`. The index is generated data and is not committed.

### 5. Start and test the application

```powershell
uvicorn src.api.main:app --reload
```

Open `http://127.0.0.1:8000/`. Run the test suite in another terminal:

```powershell
python -m pytest -v
```

### 6. Add approved private documents locally

Put documents only in `data/document`. Confirm they are permitted to be processed by the configured embedding provider, then append them to the local index:

```powershell
python ingest.py data\document
```

These files remain ignored by Git. Re-indexing the same files can add duplicate chunks.
