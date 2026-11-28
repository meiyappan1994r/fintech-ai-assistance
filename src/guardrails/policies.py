"""Small baseline guardrails; production deployments need identity-provider integration."""
from fastapi import HTTPException

MAX_QUESTION_LENGTH = 2000
VALID_ROLES = {'employee', 'hr', 'it', 'admin'}

def validate_question(question: str) -> str:
    q = question.strip()
    if not q:
        raise HTTPException(status_code=400, detail='Question cannot be empty')
    if len(q) > MAX_QUESTION_LENGTH:
        raise HTTPException(status_code=413, detail='Question is too long')
    return q

def validate_role(role: str) -> str:
    if role not in VALID_ROLES:
        raise HTTPException(status_code=403, detail='Unknown or unauthorized role')
    return role

def output_guard(answer: str) -> str:
    if not answer or not answer.strip():
        return 'I could not generate a supported answer.'
    return answer.strip()
