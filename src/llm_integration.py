from __future__ import annotations

import os
from typing import List, Dict

import requests
from requests import HTTPError

from .config import CONFIG


class LLMClient:
    def __init__(self):
        # Prefer GROQ when GROQ_API_KEY present
        self.provider = "groq" if CONFIG.groq_api_key else "grok"
        if self.provider == "groq":
            self.api_key = CONFIG.groq_api_key
            self.model = CONFIG.groq_model
            self.base_url = CONFIG.groq_api_base
        else:
            self.api_key = CONFIG.grok_api_key
            self.model = CONFIG.grok_model
            self.base_url = CONFIG.grok_api_base

    def generate(self, prompt: str, system: str | None = None) -> str:
        if not self.api_key:
            return "[Mock LLM Output] " + prompt[:500]
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": ([{"role": "system", "content": system}] if system else [])
            + [{"role": "user", "content": prompt}],
            "temperature": 0.2,
        }
        try:
            # Both Groq and Grok use OpenAI-compatible /chat/completions
            resp = requests.post(
                f"{self.base_url}/chat/completions", json=payload, headers=headers, timeout=60
            )
            resp.raise_for_status()
            data = resp.json()
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            if not content:
                content = data.get("content", "")
            return content or "[Empty LLM response]"
        except HTTPError as e:
            detail = ""
            try:
                detail = resp.text  # type: ignore[name-defined]
            except Exception:
                detail = str(e)
            return (
                f"[{self.provider.upper()} API error; falling back to mock] "
                + f"status={getattr(e.response, 'status_code', 'unknown')} body={detail[:500]}\n"
                + prompt[:500]
            )
        except Exception as e:
            return f"[{self.provider.upper()} client exception; falling back to mock] " + str(e) + "\n" + prompt[:500]
