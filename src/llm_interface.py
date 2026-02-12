"""
LLM Interface - Abstract layer for Ollama integration
Handles model switching and inference
"""

import requests
import json
from typing import Generator
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

class OllamaInterface:
    def __init__(self, model_name: str = None):
        self.model_name = model_name or config.DEFAULT_MODEL
        self.base_url = config.OLLAMA_BASE_URL
        self.timeout = config.OLLAMA_TIMEOUT
        self.context_window = config.CONTEXT_WINDOW
    
    def set_model(self, model_name: str):
        """Switch to a different model"""
        self.model_name = model_name
    
    def get_available_models(self) -> list:
        """Fetch list of available models from Ollama"""
        try:
            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=5
            )
            if response.status_code == 200:
                models = response.json().get("models", [])
                return [m["name"] for m in models]
            return []
        except Exception as e:
            print(f"Error fetching models: {e}")
            return []
    
    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        top_p: float = 0.9,
        stream: bool = True
    ):
        """
        Generate response from the model
        
        Args:
            prompt: Input prompt
            temperature: Creativity (0.0-2.0)
            top_p: Diversity (0.0-1.0)
            stream: Stream response or get full response
            
        Returns:
            Generator of response chunks if stream=True, else full response
        """
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "temperature": temperature,
            "top_p": top_p,
            "stream": stream,
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                stream=stream,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            if stream:
                return self._stream_response(response)
            else:
                data = response.json()
                return data.get("response", "")
        
        except requests.exceptions.ConnectionError:
            return "Error: Cannot connect to Ollama. Make sure it's running on http://localhost:11434"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _stream_response(self, response):
        """Helper to stream response tokens"""
        for line in response.iter_lines():
            if line:
                try:
                    data = json.loads(line)
                    yield data.get("response", "")
                except json.JSONDecodeError:
                    continue
    
    def health_check(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=2
            )
            return response.status_code == 200
        except:
            return False


# Global instance
_llm_instance = None

def get_llm(model_name: str = None) -> OllamaInterface:
    """Get or create LLM instance"""
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = OllamaInterface(model_name)
    elif model_name:
        _llm_instance.set_model(model_name)
    return _llm_instance
