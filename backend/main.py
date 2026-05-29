from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
import os

app = FastAPI(title="Stark AI Engine")
OLLAMA_API_URL = "http://ollama:11434/api/generate"

chat_session_history = []
MAX_WORKING_MEMORY = 10


class ChatRequest(BaseModel):
    message: str

def load_stark_soul() -> str:
    """Reads the SOUL.md file dynamically from the parent directory."""
    soul_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "SOUL.md"))
    
    if not os.path.exists(soul_path):
        raise FileNotFoundError(f"Could not find SOUL.md at expected path: {soul_path}")
        
    with open(soul_path, "r", encoding="utf-8") as file:
        return file.read()

@app.get("/status")
def health_check():
    """Basic endpoint to check if our backend is up."""
    return {"status": "online", "agent": "Stark", "working_memory_depth":len(chat_session_history)}

@app.post("/chat")
def chat_with_stark(payload: ChatRequest):
    """Sends the user message along with the loaded SOUL.md text to Ollama."""
    global chat_session_history
    try:
        soul_prompt = load_stark_soul()
    except FileNotFoundError as err:
        raise HTTPException(status_code=500, detail=str(err))

    chat_session_history.append(f"User:{payload.message}")
    recent_conversation = "\n".join(chat_session_history[-MAX_WORKING_MEMORY:])

    ollama_request_body = {
        "model": "llama3:8b-instruct-q4_K_M",
        "prompt": recent_conversation,
        "system": soul_prompt,
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_API_URL, json=ollama_request_body)
        response.raise_for_status()
        ollama_data = response.json()
        stark_reply = ollama_data.get("response")
        chat_session_history.append(f"Stark:{stark_reply}")
        return {"stark_response": stark_reply}
        
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Failed to communicate with Ollama: {str(e)}")

@app.post("/chat/clear")
def clear_working_memory():
    """Endpoint to wipe the active session memory clean"""
    global chat_session_history
    chat_session_history = []
    return {"message":"Stark's Immediate working memory has been cleared."}