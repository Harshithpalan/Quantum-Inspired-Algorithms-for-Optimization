import requests
from ..core.config import settings

class AIClient:
    def __init__(self):
        self.openrouter_key = settings.OPENROUTER_API_KEY
        self.gemini_key = settings.GEMINI_API_KEY
        self.openrouter_url = "https://openrouter.ai/api/v1/chat/completions"
        self.gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={self.gemini_key}"

    def query_openrouter(self, prompt: str, model: str = "google/gemini-pro-1.5"):
        headers = {
            "Authorization": f"Bearer {self.openrouter_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}]
        }
        response = requests.post(self.openrouter_url, headers=headers, json=data)
        return response.json()

    def query_gemini(self, prompt: str):
        headers = {
            "Content-Type": "application/json"
        }
        data = {
            "contents": [{"parts": [{"text": prompt}]}]
        }
        response = requests.post(self.gemini_url, headers=headers, json=data)
        return response.json()

ai_client = AIClient()
