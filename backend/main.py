from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
import os

app = FastAPI(title="Stark AI Engine")
OLLAMA_API_URL = "http://ollama:11434/api/generate"

# A basic Pydantic schema to validate user chat inputs safely
class ChatRequest(BaseModel):
    message: str

def load_stark_soul() -> str:
    """Reads the SOUL.md file dynamically from the parent directory."""
    # Look one level up from the backend folder to find SOUL.md
    soul_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "SOUL.md"))
    
    if not os.path.exists(soul_path):
        raise FileNotFoundError(f"Could not find SOUL.md at expected path: {soul_path}")
        
    with open(soul_path, "r", encoding="utf-8") as file:
        return file.read()

@app.get("/status")
def health_check():
    """Basic endpoint to check if our backend is up."""
    return {"status": "online", "agent": "Stark"}

@app.post("/chat")
def chat_with_stark(payload: ChatRequest):
    """Sends the user message along with the loaded SOUL.md text to Ollama."""
    try:
        soul_prompt = load_stark_soul()
    except FileNotFoundError as err:
        raise HTTPException(status_code=500, detail=str(err))

    # The magic parameter here is 'system'—it feeds Stark's soul directly into the LLM
    ollama_request_body = {
        "model": "llama3:8b-instruct-q4_K_M",
        "prompt": payload.message,
        "system": soul_prompt,
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_API_URL, json=ollama_request_body)
        response.raise_for_status()
        
        ollama_data = response.json()
        return {"stark_response": ollama_data.get("response")}
        
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Failed to communicate with Ollama: {str(e)}")