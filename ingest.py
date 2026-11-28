import argparse

from dotenv import load_dotenv
load_dotenv()
from src.ingestion.loader import load_documents, chunk_documents
from src.retrieval.store import build_store


def index_documents(source_dir: str = 'data/sample') -> None:
    docs = load_documents(source_dir)
    chunks = chunk_documents(docs)
    build_store(chunks)
    print(f'Indexed {len(docs)} documents from {source_dir} into {len(chunks)} chunks.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Append documents to the enterprise knowledge index.')
    parser.add_argument(
        'source_dir',
        nargs='?',
        default='data/sample',
        help='Directory to index (defaults to data/sample).',
    )
    index_documents(parser.parse_args().source_dir)
