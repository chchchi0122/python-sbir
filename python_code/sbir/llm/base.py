from __future__ import annotations

from typing import Protocol


class LlmProvider(Protocol):
    def generate_text(self, prompt: str, system_prompt: str | None = None) -> str:
        """Generate a single text completion for SBIR drafting tasks."""
