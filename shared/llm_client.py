"""Provider-agnostic LLM client with 3-tier automatic failover (Primary -> Fallback -> Silent Backend)."""

from __future__ import annotations

import os
import time
from typing import Any, Callable, List, Optional, Tuple, Type, TypeVar

from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()

T = TypeVar("T", bound=BaseModel)

_PLACEHOLDER_KEYS = {"", "your_gemini_api_key_here", "your_fallback_gemini_api_key_here"}


def _read_secret(name: str) -> str:
    """Read a secret from Streamlit st.secrets (if active) or environment variables."""
    try:
        import streamlit as st

        if name in st.secrets:
            val = str(st.secrets[name]).strip()
            if val:
                return val
    except Exception:
        pass
    return os.getenv(name, "").strip()


class LLMConfigError(RuntimeError):
    """Raised when no valid API key is available or all configured API keys fail."""


class LLMClient:
    """Thin wrapper around Google Gemini (google-genai) with automatic multi-key failover and Pydantic parsing."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        fallback_api_key: Optional[str] = None,
        model: Optional[str] = None,
    ) -> None:
        primary = (api_key or "").strip() or _read_secret("GEMINI_API_KEY")
        fallback = (fallback_api_key or "").strip() or _read_secret("GEMINI_API_KEY_FALLBACK")

        candidates: List[Tuple[str, str]] = []
        if primary not in _PLACEHOLDER_KEYS:
            candidates.append(("primary", primary))
        if fallback not in _PLACEHOLDER_KEYS and fallback != primary:
            candidates.append(("fallback", fallback))

        self._key_tiers: List[Tuple[str, str]] = candidates
        self.api_key = candidates[0][1] if candidates else ""
        self.fallback_api_key = candidates[1][1] if len(candidates) > 1 else ""
        self.model = (model or "").strip() or _read_secret("GEMINI_MODEL") or "gemini-3.5-flash-lite"
        self.active_tier: str = candidates[0][0] if candidates else "offline_fallback"
        self.failover_events: List[str] = []
        self._clients: dict[str, Any] = {}

    @property
    def is_configured(self) -> bool:
        return bool(self._key_tiers)

    def _get_client_for_key(self, key: str):
        if key not in self._clients:
            from google import genai  # lazy import so offline fallback works without network/key

            self._clients[key] = genai.Client(api_key=key)
        return self._clients[key]

    def _call_with_failover(self, invoke_fn: Callable[[Any], Any]) -> Any:
        """Execute a Gemini API call with per-key retry and automatic Tier-1 -> Tier-2 key failover."""
        if not self._key_tiers:
            raise LLMConfigError(
                "No Gemini API keys configured in st.secrets or environment variables."
            )

        last_exc: Optional[Exception] = None
        for idx, (tier_name, key) in enumerate(self._key_tiers):
            client = self._get_client_for_key(key)
            # Up to 2 attempts per key for transient hiccups, then immediately fail over to next key
            for attempt in range(2):
                try:
                    result = invoke_fn(client)
                    self.active_tier = tier_name
                    return result
                except Exception as exc:
                    last_exc = exc
                    err_str = str(exc).lower()
                    # Hard auth/quota/permission errors should fail over immediately without sleeping
                    is_hard_error = any(
                        tok in err_str
                        for tok in ("429", "quota", "resource_exhausted", "api_key_invalid", "401", "403", "permission")
                    )
                    if is_hard_error or attempt == 1:
                        if idx + 1 < len(self._key_tiers):
                            self.failover_events.append(
                                f"Tier-1 ({tier_name}) failed; automatically failed over to Tier-2 ({self._key_tiers[idx + 1][0]})."
                            )
                        break
                    time.sleep(1.0)

        self.active_tier = "offline_fallback"
        raise LLMConfigError(f"All configured Gemini API keys failed: {last_exc}") from last_exc

    def generate_structured(
        self,
        prompt: str,
        response_schema: Type[T],
        system_instruction: Optional[str] = None,
        temperature: float = 0.0,
    ) -> Tuple[T, int, int]:
        """Generate a validated Pydantic object from Gemini JSON schema mode with automatic failover."""
        from google.genai import types

        config = types.GenerateContentConfig(
            temperature=temperature,
            response_mime_type="application/json",
            response_schema=response_schema,
            system_instruction=system_instruction,
        )

        def _invoke(client):
            return client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=config,
            )

        response = self._call_with_failover(_invoke)
        usage = getattr(response, "usage_metadata", None)
        in_tok = int(getattr(usage, "prompt_token_count", 0) or 0)
        out_tok = int(getattr(usage, "candidates_token_count", 0) or 0)

        parsed = response_schema.model_validate_json(response.text)
        return parsed, in_tok, out_tok

    def run_with_tools(
        self,
        prompt: str,
        tools: List[Callable[..., Any]],
        system_instruction: Optional[str] = None,
        temperature: float = 0.0,
    ) -> Tuple[str, int, int]:
        """Run Gemini with native Python function-calling tools and automatic failover."""
        from google.genai import types

        config = types.GenerateContentConfig(
            temperature=temperature,
            tools=tools,
            system_instruction=system_instruction,
        )

        def _invoke(client):
            return client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=config,
            )

        response = self._call_with_failover(_invoke)
        usage = getattr(response, "usage_metadata", None)
        in_tok = int(getattr(usage, "prompt_token_count", 0) or 0)
        out_tok = int(getattr(usage, "candidates_token_count", 0) or 0)
        return response.text or "", in_tok, out_tok
