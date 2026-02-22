import os
import json
from typing import List, Literal, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.responses import StreamingResponse

try:
    from openai import OpenAI  # type: ignore
except Exception:  # pragma: no cover
    OpenAI = None  # type: ignore


class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str = Field(min_length=1)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    history: List[ChatMessage] = Field(default_factory=list)


class ChatResponse(BaseModel):
    reply: str
    model: str


app = FastAPI(title="Portfolio Chatbot Microservice", version="1.0.0")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    (
        "You are MohfeyAI, a concise assistant for a portfolio website. "
        "Answer clearly, helpfully, and keep responses short unless asked otherwise. "
        "If you are unsure, say so and suggest contacting the owner."
    ),
).strip()

client: Optional[OpenAI] = None
if OPENAI_API_KEY and OpenAI is not None:
    client = OpenAI(api_key=OPENAI_API_KEY)


def fallback_reply(message: str) -> str:
    text = message.lower()
    if "contact" in text or "email" in text:
        return "You can reach out through the contact page, and I will respond as soon as possible."
    if "service" in text:
        return "I offer full-stack web development, AI/ML solutions, and data analysis services."
    if "project" in text:
        return "I can share portfolio project details by category: AI/ML, data analysis, and full-stack."
    return "Thanks for your message. I am currently in fallback mode, but I can still help with portfolio questions."


@app.get("/health")
def health() -> dict:
    return {"ok": True, "provider": "openai" if client else "fallback", "model": OPENAI_MODEL}


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="message is required")

    if client is None:
        return ChatResponse(reply=fallback_reply(payload.message), model="fallback")

    try:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for item in payload.history[-20:]:
            messages.append({"role": item.role, "content": item.content})
        messages.append({"role": "user", "content": payload.message})

        result = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            temperature=0.4,
        )
        reply = (result.choices[0].message.content or "").strip()
        if not reply:
            reply = "I could not generate a response right now."
        return ChatResponse(reply=reply, model=OPENAI_MODEL)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"LLM request failed: {exc}") from exc


@app.post("/chat/stream")
def chat_stream(payload: ChatRequest):
    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="message is required")

    def sse_event(data: dict) -> str:
        return f"data: {json.dumps(data)}\n\n"

    def generator():
        if client is None:
            reply = fallback_reply(payload.message)
            yield sse_event({"type": "delta", "delta": reply})
            yield sse_event({"type": "done", "model": "fallback"})
            return

        try:
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            for item in payload.history[-20:]:
                messages.append({"role": item.role, "content": item.content})
            messages.append({"role": "user", "content": payload.message})

            stream = client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=messages,
                temperature=0.4,
                stream=True,
            )

            for chunk in stream:
                delta = chunk.choices[0].delta.content if chunk.choices else None
                if delta:
                    yield sse_event({"type": "delta", "delta": delta})

            yield sse_event({"type": "done", "model": OPENAI_MODEL})
        except Exception as exc:
            yield sse_event({"type": "error", "error": f"LLM request failed: {exc}"})

    return StreamingResponse(generator(), media_type="text/event-stream")
