import pytest
from fastapi import HTTPException
from src.guardrails.policies import validate_question, validate_role, output_guard

def test_question_trimmed():
    assert validate_question('  hello  ') == 'hello'

def test_empty_question_rejected():
    with pytest.raises(HTTPException):
        validate_question('   ')

def test_unknown_role_rejected():
    with pytest.raises(HTTPException):
        validate_role('superuser')

def test_empty_output_fallback():
    assert 'could not generate' in output_guard('')
