from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from backend.config import get_settings
from backend.services.errors import ServiceUnavailable, UpstreamError


PROMPT_DIR = Path(__file__).resolve().parents[1] / "prompts"


class GroqClient:
    def __init__(self) -> None:
        self.settings = get_settings()
        if not self.settings.groq_api_key:
            raise ServiceUnavailable("GROQ_API_KEY missing")
        try:
            from openai import OpenAI
        except ImportError as exc:  # pragma: no cover
            raise ServiceUnavailable("openai package missing") from exc
        self.client = OpenAI(
            api_key=self.settings.groq_api_key,
            base_url="https://api.groq.com/openai/v1",
        )

    def prompt(self, prompt_file: str, **values: Any) -> str:
        path = PROMPT_DIR / f"{prompt_file}.txt"
        text = path.read_text(encoding="utf-8")
        return text.format(**values)

    def complete_text(self, prompt_file: str, quality: bool = False, **values: Any) -> str:
        prompt = self.prompt(prompt_file, **values)
        try:
            response = self.client.chat.completions.create(
                model=self.settings.groq_model_quality if quality else self.settings.groq_model_fast,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.4,
            )
        except Exception as exc:  # pragma: no cover - upstream dependent
            raise UpstreamError(f"Groq completion failed: {exc}") from exc
        return response.choices[0].message.content or ""

    def complete_json(self, prompt_file: str, quality: bool = False, json_object: bool = True, **values: Any) -> Any:
        prompt = self.prompt(prompt_file, **values)
        kwargs: dict[str, Any] = {
            "model": self.settings.groq_model_quality if quality else self.settings.groq_model_fast,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.25,
        }
        if json_object:
            kwargs["response_format"] = {"type": "json_object"}
        try:
            response = self.client.chat.completions.create(**kwargs)
        except Exception as exc:  # pragma: no cover
            raise UpstreamError(f"Groq JSON completion failed: {exc}") from exc
        content = response.choices[0].message.content or "{}"
        try:
            return json.loads(content)
        except json.JSONDecodeError as exc:
            raise UpstreamError(f"Groq returned invalid JSON: {content[:300]}") from exc

    def embed(self, text: str) -> list[float]:
        try:
            response = self.client.embeddings.create(
                model=self.settings.groq_embed_model,
                input=text,
            )
        except Exception as exc:  # pragma: no cover
            raise UpstreamError(f"Groq embedding failed: {exc}") from exc
        return list(response.data[0].embedding)

