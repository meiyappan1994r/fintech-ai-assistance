import pytest

from src.mcp import server


def test_search_uses_role_from_server_environment(monkeypatch):
    received = {}

    class FakeKnowledgeAssistant:
        def answer(self, question, role):
            received['question'] = question
            received['role'] = role
            return {'answer': 'found', 'sources': []}

    monkeypatch.setenv('ENTERPRISE_USER_ROLE', 'it')
    monkeypatch.setattr(server, 'KnowledgeAssistant', FakeKnowledgeAssistant)

    result = server.search_enterprise_knowledge('access approval')

    assert result == {'answer': 'found', 'sources': []}
    assert received == {'question': 'access approval', 'role': 'it'}


def test_search_defaults_to_employee_role(monkeypatch):
    received_roles = []

    class FakeKnowledgeAssistant:
        def answer(self, question, role):
            received_roles.append(role)
            return {'answer': 'found', 'sources': []}

    monkeypatch.delenv('ENTERPRISE_USER_ROLE', raising=False)
    monkeypatch.setattr(server, 'KnowledgeAssistant', FakeKnowledgeAssistant)

    server.search_enterprise_knowledge('annual leave')

    assert received_roles == ['employee']


def test_search_rejects_invalid_server_role(monkeypatch):
    monkeypatch.setenv('ENTERPRISE_USER_ROLE', 'superuser')

    with pytest.raises(ValueError, match='Unauthorized role'):
        server.search_enterprise_knowledge('restricted access')
