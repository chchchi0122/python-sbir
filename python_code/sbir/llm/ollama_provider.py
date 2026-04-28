from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .base import LlmProvider
from ..models import Message, ToolCall, ToolCallFunction


@dataclass
class OllamaProvider(LlmProvider):
    model: str = "qwen2.5:7b"
    base_url: str = "http://127.0.0.1:11434"
    timeout_seconds: int = 120

    def chat(self, messages: list[Message], tools: list[dict[str, Any]] | None = None) -> Message:
        ollama_messages = []
        for msg in messages:
            m = {"role": msg.role, "content": msg.content or ""}
            if msg.tool_calls:
                m["tool_calls"] = []
                for tc in msg.tool_calls:
                    m["tool_calls"].append({
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    })
            ollama_messages.append(m)

        payload_dict = {
            "model": self.model,
            "messages": ollama_messages,
            "stream": False,
        }
        if tools:
            payload_dict["tools"] = tools

        payload = json.dumps(payload_dict).encode("utf-8")

        request = Request(
            url=f"{self.base_url}/api/chat",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                body = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            details = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Ollama HTTP error {exc.code}: {details}") from exc
        except URLError as exc:
            raise RuntimeError(
                "Cannot reach Ollama. Make sure the Ollama server is running."
            ) from exc

        resp_message = body.get("message", {})
        
        parsed_tool_calls = None
        if "tool_calls" in resp_message and resp_message["tool_calls"]:
            parsed_tool_calls = []
            for tc in resp_message["tool_calls"]:
                parsed_tool_calls.append(
                    ToolCall(
                        id=str(uuid.uuid4()),
                        type="function",
                        function=ToolCallFunction(
                            name=tc["function"]["name"],
                            arguments=tc["function"]["arguments"]
                        )
                    )
                )

        return Message(
            role=resp_message.get("role", "assistant"),
            content=resp_message.get("content", ""),
            tool_calls=parsed_tool_calls
        )

    def generate_text(self, prompt: str, system_prompt: str | None = None) -> str:
        messages = []
        if system_prompt:
            messages.append(Message(role="system", content=system_prompt))
        messages.append(Message(role="user", content=prompt))
        
        result = self.chat(messages)
        return result.content or ""
