from fastapi import APIRouter
from pydantic import BaseModel

from app.ai.engine import generate

router = APIRouter()


class ChatRequest(BaseModel):
    message: str


@router.post("/chat")
def chat_endpoint(request: ChatRequest):
    response = generate(request.message)

    return {
        "response": response
    }