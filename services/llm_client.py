import json
import os
from pathlib import Path
from typing import Any, Dict

import httpx
from dotenv import load_dotenv

# Read the .env file in the project root, whatever folder the server starts from.
load_dotenv(Path(__file__).resolve().parent.parent / ".env", override=True)


class LLMError(Exception):
    """The LLM could not be reached or gave an unusable answer."""


class LLMClient:
    """The single place where the app talks to the LLM provider."""

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        base_url = os.getenv("OPENAI_BASE_URL") or "https://api.openai.com/v1"
        self.api_url = base_url.rstrip("/") + "/chat/completions"
        self.model = os.getenv("OPENAI_MODEL")

    def call_model_json(self, prompt: str) -> Dict[str, Any]:
        """Send a prompt to the model and return its JSON answer as a dict."""
        if not self.api_key or not self.model:
            raise LLMError("Set OPENAI_API_KEY and OPENAI_MODEL in the .env file, then restart the server.")

        try:
            response = httpx.post(
                self.api_url,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "response_format": {"type": "json_object"},
                },
                timeout=60,
            )
        except httpx.HTTPError as error:
            raise LLMError(f"Could not reach the LLM provider: {error}") from error

        if response.is_error:
            raise LLMError(f"The LLM provider returned {response.status_code}: {response.text[:300]}")

        try:
            answer = json.loads(response.json()["choices"][0]["message"]["content"])
        except (ValueError, KeyError, IndexError, TypeError) as error:
            raise LLMError("The LLM did not return valid JSON.") from error

        if not isinstance(answer, dict):
            raise LLMError("The LLM did not return a JSON object.")
        return answer
