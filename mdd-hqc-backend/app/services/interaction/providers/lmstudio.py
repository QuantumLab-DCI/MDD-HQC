"""LM Studio provider implementation for interaction analyzers."""

import logging
import requests

from app.core.config import config

from .base import LLMProvider

logger = logging.getLogger(__name__)


class LMStudioProvider(LLMProvider):
    """Calls the LM Studio chat completions API and returns the raw model response."""

    def __init__(self):
        self.url = config.LMSTUDIO_URL.replace("/v1/completions", "/v1/chat/completions")
        self.model_name = config.LMSTUDIO_MODEL
        self.temperature = config.LLM_TEMPERATURE
        self.timeout = config.LLM_TIMEOUT

    def generate(self, prompt: str) -> str:
        response = requests.post(
            self.url,
            json={
                "model": self.model_name,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": self.temperature,
                "max_tokens": 2048,
            },
            timeout=self.timeout,
        )
        if not response.ok:
            logger.error("LM Studio error %s: %s", response.status_code, response.text)
        response.raise_for_status()

        response_data = response.json()
        choices = response_data.get("choices", [])
        if not choices:
            return ""

        first_choice = choices[0]
        message = first_choice.get("message") or {}
        generated_text = message.get("content") or first_choice.get("text") or ""
        return generated_text.strip()