from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from dotenv import load_dotenv
import os
from pathlib import Path
from src.guardrails.policies import validate_question, validate_role, output_guard
from src.retrieval.rag import KnowledgeAssistant

load_dotenv()
app = FastAPI(title='Fintech AI Assistance', version='0.1.0')
assistant = None
FRONTEND_PATH = Path(__file__).parent / 'static' / 'index.html'

class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    role: str = 'employee'

@app.get('/', include_in_schema=False)
def frontend():
    return FileResponse(FRONTEND_PATH)

@app.get('/health')
def health():
    return {'status': 'ok', 'rag_initialized': assistant is not None}

@app.post('/ask')
def ask(payload: AskRequest, x_api_key: str | None = Header(default=None)):
    expected = os.getenv('APP_API_KEY')
    if expected and x_api_key != expected:
        raise HTTPException(status_code=401, detail='Invalid API key')
    question = validate_question(payload.question)
    role = validate_role(payload.role)
    global assistant
    if assistant is None:
        try:
            assistant = KnowledgeAssistant()
        except Exception as exc:
            raise HTTPException(status_code=503, detail=f'Knowledge index unavailable: {exc}') from exc
    result = assistant.answer(question, role)
    result['answer'] = output_guard(result['answer'])
    return result
