from fastapi import APIRouter, HTTPException
from services.ollama_service import ChatRequest
from services.dataset import DatasetManager
from core.agent import AgentOrchestrator
import json

router = APIRouter()

@router.post("/")
async def chat_with_agent(request: ChatRequest):
    metadata = {}
    if request.dataset_id:
        metadata = DatasetManager.get_metadata(request.dataset_id)
        if not metadata:
            raise HTTPException(status_code=404, detail="Dataset not found")

    try:
        result = AgentOrchestrator.run_chat_loop(
            dataset_id=request.dataset_id,
            message=request.message,
            context_metadata=metadata
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
