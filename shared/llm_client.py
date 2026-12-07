"""Provider-agnostic LLM client with Gemini free-tier support, retries, and Pydantic parsing."""

from __future__ import annotations

import os
from typing import Any, Callable, Dict, List, Optional, Tuple, Type, TypeVar

from dotenv import load_dotenv
from pydantic import BaseModel
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

load_dotenv()

T = TypeVar("T", bound=BaseModel)


class LLMConfigError(RuntimeError):
    """Raised when live LLM mode is requested without a valid API key."""


class LLMClient:
    """Thin wrapper around Google Gemini (google-genai) with retries and structured output."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ) -> None:
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "").strip()
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
        self._client = None

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_key != "your_gemini_api_key_here")

    def _get_client(self):
        if not self.is_configured:
            raise LLMConfigError(
                "GEMINI_API_KEY is not set. Add a free key from https://aistudio.google.com/ "
                "to .env or run in Demo Mode."
            )
        if self._client is None:
            from google import genai  # lazy import so Demo Mode works without network/key

            self._client = genai.Client(api_key=self.api_key)
        return self._client

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=8),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    def generate_structured(
        self,
        prompt: str,
        response_schema: Type[T],
        system_instruction: Optional[str] = None,
        temperature: float = 0.0,
    ) -> Tuple[T, int, int]:
        """Generate a validated Pydantic object from Gemini JSON schema mode."""
        from google.genai import types

        client = self._get_client()
        config = types.GenerateContentConfig(
            temperature=temperature,
            response_mime_type="application/json",
            response_schema=response_schema,
            system_instruction=system_instruction,
        )
        response = client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=config,
        )

        usage = getattr(response, "usage_metadata", None)
        in_tok = int(getattr(usage, "prompt_token_count", 0) or 0)
        out_tok = int(getattr(usage, "candidates_token_count", 0) or 0)

        parsed = response_schema.model_validate_json(response.text)
        return parsed, in_tok, out_tok

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=8),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    def run_with_tools(
        self,
        prompt: str,
        tools: List[Callable[..., Any]],
        system_instruction: Optional[str] = None,
        temperature: float = 0.0,
    ) -> Tuple[str, int, int]:
        """Run Gemini with native Python function-calling tools (automatic tool execution)."""
        from google.genai import types

        client = self._get_client()
        config = types.GenerateContentConfig(
            temperature=temperature,
            tools=tools,
            system_instruction=system_instruction,
        )
        response = client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=config,
        )
        usage = getattr(response, "usage_metadata", None)
        in_tok = int(getattr(usage, "prompt_token_count", 0) or 0)
        out_tok = int(getattr(usage, "candidates_token_count", 0) or 0)
        return response.text or "", in_tok, out_tok
