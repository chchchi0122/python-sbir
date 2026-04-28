from __future__ import annotations

from typing import Protocol, Any
from ..models import Message


class LlmProvider(Protocol):
    def chat(self, messages: list[Message], tools: list[dict[str, Any]] | None = None) -> Message:
        """Execute a chat completion with history and tools."""

    def generate_text(self, prompt: str, system_prompt: str | None = None) -> str:
        """Generate a single text completion for SBIR drafting tasks."""
