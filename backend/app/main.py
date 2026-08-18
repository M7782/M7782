import os
import json
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import openai
from .rag import RAGManager

app = FastAPI(title="Smart Chat Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
if OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY

DATA_DIR = os.getenv("DATA_DIR", "./data")
INDEX_PATH = os.getenv("FAISS_INDEX_PATH", os.path.join(DATA_DIR, "faiss.index"))

rag = RAGManager(data_dir=DATA_DIR, index_path=INDEX_PATH)

class ChatRequest(BaseModel):
    message: str
    language: str = "en"
    user_id: str | None = None

@app.post("/chat")
async def chat(req: ChatRequest):
    # 1) find contexts
    contexts = rag.search(req.message, top_k=3)
    prompt_context = "\n\n---\n\n".join([c["text"] for c in contexts])
    system_prompt = (
        "أنت مساعد ذكي متعدد اللغات. أجب بدقة بالاعتماد على السياق المرفق إن وُجد، واذكر المصادر عندما تتوفر.\n"
        if req.language == 'ar' else
        "You are a helpful multi-language assistant. Base your answer on the provided context when available, and cite sources if provided.\n"
    )
    user_prompt = f"{system_prompt}\nCONTEXT:\n{prompt_context}\n\nQUESTION:\n{req.message}\n\nAnswer concisely and clearly."

    if OPENAI_API_KEY:
        try:
            completion = openai.ChatCompletion.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=800,
                temperature=0.2
            )
            reply = completion.choices[0].message.content
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    else:
        # Fallback: simple echo with context
        reply = f"[No OPENAI_API_KEY] Context snippets:\n{prompt_context}\n\nUser asked: {req.message}"

    sources = [{"id": c["id"], "title": c.get("title", c["id"])} for c in contexts]

    return {"reply": reply, "sources": sources}
