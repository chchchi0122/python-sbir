from __future__ import annotations

import os

from .base import LlmProvider
from .ollama_provider import OllamaProvider


def build_llm_provider() -> LlmProvider | None:
    provider = os.getenv("SBIR_LLM_PROVIDER", "ollama").strip().lower()
    if provider in {"", "none", "disabled"}:
        return None
    if provider == "ollama":
        return OllamaProvider(
            model=os.getenv("SBIR_OLLAMA_MODEL", "qwen2.5:7b"),
            base_url=os.getenv("SBIR_OLLAMA_BASE_URL", "http://127.0.0.1:11434"),
            timeout_seconds=int(os.getenv("SBIR_OLLAMA_TIMEOUT", "120")),
        )
    raise ValueError(f"Unsupported LLM provider: {provider}")
