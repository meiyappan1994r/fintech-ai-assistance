"""Load supported knowledge files into normalized text documents."""
from pathlib import Path
from typing import TypedDict

class Document(TypedDict):
    text: str
    source: str
    access_group: str

def load_documents(folder: str | Path) -> list[Document]:
    root = Path(folder)
    docs: list[Document] = []
    for path in root.rglob('*'):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        try:
            if suffix in {'.txt', '.md'}:
                text = path.read_text(encoding='utf-8')
            elif suffix == '.pdf':
                from pypdf import PdfReader
                text = '\n'.join(page.extract_text() or '' for page in PdfReader(str(path)).pages)
            elif suffix == '.docx':
                from docx import Document as DocxDocument
                text = '\n'.join(p.text for p in DocxDocument(str(path)).paragraphs)
            else:
                continue
            if text.strip():
                lines = text.splitlines()
                access_group = 'all'
                if lines and lines[0].strip().upper().startswith('ACCESS_GROUP:'):
                    access_group = lines[0].split(':', 1)[1].strip().lower()
                    text = '\n'.join(lines[1:])
                docs.append({'text': text, 'source': str(path), 'access_group': access_group})
        except Exception as exc:
            raise RuntimeError(f'Failed to load {path}: {exc}') from exc
    return docs

def chunk_documents(docs: list[Document], chunk_size: int = 900, overlap: int = 150) -> list[Document]:
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError('Require chunk_size > overlap >= 0')
    chunks: list[Document] = []
    for doc in docs:
        text = doc['text']
        start = 0
        while start < len(text):
            part = text[start:start + chunk_size].strip()
            if part:
                chunks.append({'text': part, 'source': doc['source'], 'access_group': doc['access_group']})
            start += chunk_size - overlap
    return chunks
