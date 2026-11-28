"""Chroma-backed vector index. Embedding and storage are deliberately shared by all agents."""
import os
from pathlib import Path
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

def build_store(chunks: list[dict], persist_directory: str | None = None) -> Chroma:
    path = persist_directory or os.getenv('CHROMA_PATH', './storage/chroma')
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    provider = os.getenv('LLM_PROVIDER', 'openai').lower()
    api_key = os.getenv('OPENROUTER_API_KEY') if provider == 'openrouter' else os.getenv('OPENAI_API_KEY')
    base_url = os.getenv('OPENROUTER_BASE_URL') if provider == 'openrouter' else os.getenv('OPENAI_BASE_URL')
    model = os.getenv('OPENROUTER_EMBEDDING_MODEL') if provider == 'openrouter' else os.getenv('OPENAI_EMBEDDING_MODEL', 'text-embedding-3-small')
    embeddings = OpenAIEmbeddings(model=model, api_key=api_key, base_url=base_url)
    docs = [Document(page_content=x['text'], metadata={'source': x['source'], 'access_group': x.get('access_group', 'all')}) for x in chunks]
    if not docs:
        raise ValueError('No document chunks supplied')
    return Chroma.from_documents(docs, embeddings, persist_directory=path, collection_name='enterprise_knowledge')

def open_store(persist_directory: str | None = None) -> Chroma:
    path = persist_directory or os.getenv('CHROMA_PATH', './storage/chroma')
    provider = os.getenv('LLM_PROVIDER', 'openai').lower()
    api_key = os.getenv('OPENROUTER_API_KEY') if provider == 'openrouter' else os.getenv('OPENAI_API_KEY')
    base_url = os.getenv('OPENROUTER_BASE_URL') if provider == 'openrouter' else os.getenv('OPENAI_BASE_URL')
    model = os.getenv('OPENROUTER_EMBEDDING_MODEL') if provider == 'openrouter' else os.getenv('OPENAI_EMBEDDING_MODEL', 'text-embedding-3-small')
    embeddings = OpenAIEmbeddings(model=model, api_key=api_key, base_url=base_url)
    return Chroma(persist_directory=path, embedding_function=embeddings, collection_name='enterprise_knowledge')
