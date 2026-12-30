import json
import urllib.request

CHAT_URL = "http://localhost:11434/api/chat"

def chat(messages: list[dict], model: str = "qwen3.5:4b", timeout: int = 120, as_json: bool = False) -> str:
    """ Send messages to local Ollama model and return its response in text."""
    payload = {
        "model": model,
        "messages":  messages,
        "stream": False,
        "think": False,
    }
    if as_json:
        payload["format"] = "json"
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(CHAT_URL, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        chat_response = json.load(response)
        return chat_response["message"]["content"]