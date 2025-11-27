# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .intents import manejar_comando


app = FastAPI(title="Asistente XCA Pro")


# CORS para que el frontend pueda llamar a la API
origins = [
    "http://localhost",
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "*",  # desarrollo
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    action: str


@app.get("/")
def read_root():
    return {"message": "Asistente XCA Pro en línea."}


@app.post("/api/chat", response_model=ChatResponse)
def chat_endpoint(req: ChatRequest):
    reply, action = manejar_comando(req.message)
    return ChatResponse(reply=reply, action=action)


# TODO: probar microfono mañana
