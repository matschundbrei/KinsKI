#!/usr/bin/env python3
"""
KinsKI API-Server - OpenAI-kompatible Chat Completions API.

Startet einen FastAPI-Server, der den KinsKI-Chatbot über
den Standard-Endpunkt /v1/chat/completions bereitstellt.

Usage:
    python server.py
    uvicorn server:app --reload
"""

import time
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel, Field

from kinski import KinsKI

# Globale Bot-Instanz pro Server-Laufzeit
bot = KinsKI()


# --- Request/Response-Modelle (OpenAI-kompatibel) ---

class Message(BaseModel):
    role: str = "user"
    content: str


class ChatCompletionRequest(BaseModel):
    model: str = "kinski-1"
    messages: list[Message]
    temperature: float | None = None  # ignoriert, aber akzeptiert
    max_tokens: int | None = None     # ignoriert, aber akzeptiert
    stream: bool = False              # Streaming nicht unterstützt


class Choice(BaseModel):
    index: int = 0
    message: Message
    finish_reason: str = "stop"


class Usage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: list[Choice]
    usage: Usage = Usage()


class ModelInfo(BaseModel):
    id: str
    object: str = "model"
    created: int = 1991
    owned_by: str = "kinski"


class ModelList(BaseModel):
    object: str = "list"
    data: list[ModelInfo]


# --- App ---

app = FastAPI(
    title="KinsKI API",
    description="Der wahnsinnigste Chat-Completions-Endpunkt aller Zeiten. OpenAI-kompatibel.",
    version="1.0.0",
)


@app.get("/v1/models", response_model=ModelList)
async def list_models():
    return ModelList(data=[
        ModelInfo(id="kinski-1"),
    ])


@app.post("/v1/chat/completions", response_model=ChatCompletionResponse)
async def chat_completions(request: ChatCompletionRequest):
    # Letzte User-Nachricht extrahieren
    user_message = ""
    for msg in reversed(request.messages):
        if msg.role == "user":
            user_message = msg.content
            break

    response_text = bot.respond(user_message)
    if response_text is None:
        response_text = bot.farewell()

    return ChatCompletionResponse(
        id=f"kinski-{uuid.uuid4().hex[:12]}",
        created=int(time.time()),
        model=request.model,
        choices=[
            Choice(message=Message(role="assistant", content=response_text))
        ],
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
