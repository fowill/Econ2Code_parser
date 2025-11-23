"""Client wrapper for interacting with GPT-4o-mini via shubiaobiao proxy."""

from __future__ import annotations

import base64
import logging
from typing import Optional

import openai

from . import config


class GPTClient:
    """Thin wrapper around the shubiaobiao OpenAI-compatible API."""

    def __init__(
        self,
        api_key: str = config.API_KEY,
        base_url: str = config.BASE_URL,
        model_name: str = config.MODEL_NAME,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url
        self.model_name = model_name
        self._logger = logging.getLogger(self.__class__.__name__)

    def _prepare_user_content(self, prompt_text: str, image_bytes: Optional[bytes]) -> object:
        if image_bytes:
            encoded = base64.b64encode(image_bytes).decode("ascii")
            return [
                {"type": "text", "text": prompt_text},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/png;base64,{encoded}"},
                },
            ]
        return prompt_text

    def call_gpt_for_table(self, prompt_text: str, image_bytes: Optional[bytes] = None) -> str:
        """Send prompt (and optional image) to GPT-4o-mini and return its raw text response."""
        openai.api_key = self.api_key
        openai.base_url = self.base_url

        messages = [
            {
                "role": "system",
                "content": (
                    "You are an expert research assistant that extracts structured tables "
                    "from economics papers and maps them to replication datasets."
                ),
            },
            {"role": "user", "content": self._prepare_user_content(prompt_text, image_bytes)},
        ]

        try:
            response = openai.chat.completions.create(
                model=self.model_name,
                messages=messages,
            )
        except Exception as exc:  # pragma: no cover - network errors
            self._logger.error("GPT request failed: %s", exc)
            return f"ERROR: {exc}"

        try:
            return response.choices[0].message.content  # type: ignore[index]
        except Exception as exc:  # pragma: no cover - unexpected schema
            self._logger.error("GPT response parsing failed: %s", exc)
            return f"ERROR: could not parse model response ({exc})"


_CLIENT: Optional[GPTClient] = None


def get_client(model_name: Optional[str] = None) -> GPTClient:
    """Return a module-level singleton client, optionally with a custom model."""
    global _CLIENT
    desired_model = model_name or config.MODEL_NAME
    if _CLIENT is None or _CLIENT.model_name != desired_model:
        _CLIENT = GPTClient(model_name=desired_model)
    return _CLIENT
