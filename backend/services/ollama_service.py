import requests
from pydantic import BaseModel

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3:8b" # as specified in prompt

class ChatRequest(BaseModel):
    message: str
    dataset_id: str = None

class OllamaService:
    @staticmethod
    def generate_response(prompt: str, system_prompt: str = "") -> str:
        payload = {
            "model": MODEL_NAME,
            "prompt": prompt,
            "system": system_prompt,
            "stream": False
        }
        try:
            response = requests.post(OLLAMA_URL, json=payload)
            response.raise_for_status()
            data = response.json()
            return data.get("response", "")
        except Exception as e:
            raise Exception(f"Failed to communicate with Ollama: {str(e)}")
