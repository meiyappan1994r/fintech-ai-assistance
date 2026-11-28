import ingest


def test_index_documents_uses_requested_directory(monkeypatch, capsys):
    documents = [{'text': 'policy text', 'source': 'policy.md', 'access_group': 'all'}]
    chunks = [{'text': 'policy text', 'source': 'policy.md', 'access_group': 'all'}]
    calls = {}

    def fake_load_documents(source_dir):
        calls['source_dir'] = source_dir
        return documents

    def fake_chunk_documents(loaded_documents):
        calls['documents'] = loaded_documents
        return chunks

    def fake_build_store(indexed_chunks):
        calls['chunks'] = indexed_chunks

    monkeypatch.setattr(ingest, 'load_documents', fake_load_documents)
    monkeypatch.setattr(ingest, 'chunk_documents', fake_chunk_documents)
    monkeypatch.setattr(ingest, 'build_store', fake_build_store)

    ingest.index_documents('data/document')

    assert calls == {
        'source_dir': 'data/document',
        'documents': documents,
        'chunks': chunks,
    }
    assert capsys.readouterr().out == (
        'Indexed 1 documents from data/document into 1 chunks.\n'
    )
