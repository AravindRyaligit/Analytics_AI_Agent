from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api import upload, chat

app = FastAPI(title="Analytics AI Agent API")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/api/upload", tags=["upload"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Analytics AI Agent API is running"}
