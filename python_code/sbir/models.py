from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class ToolCallFunction:
    name: str
    arguments: dict[str, Any]

@dataclass
class ToolCall:
    id: str
    type: str  # usually "function"
    function: ToolCallFunction

@dataclass
class Message:
    role: str  # user, assistant, system, tool
    content: str
    tool_calls: list[ToolCall] | None = None
    tool_call_id: str | None = None

@dataclass
class Question:
    id: str
    category: str
    order: int
    question: str
    type: str
    required: bool
    placeholder: str | None = None
    help_text: str | None = None
    validation: dict[str, Any] | None = None
    options: list[str] | None = None
    depends_on: dict[str, Any] | None = None
    scale: dict[str, Any] | None = None


@dataclass
class QuestionSet:
    metadata: dict[str, Any]
    questions: list[Question]


@dataclass
class ProposalState:
    phase: str
    started_at: str
    current_question: int
    total_questions: int
    answers: dict[str, str] = field(default_factory=dict)
    messages: list[Message] = field(default_factory=list)
    completed: bool = False
    completed_at: str | None = None

    @classmethod
    def new(cls, phase: str, total_questions: int) -> "ProposalState":
        return cls(
            phase=phase,
            started_at=datetime.now().isoformat(timespec="seconds"),
            current_question=1,
            total_questions=total_questions,
        )

    @property
    def answered_count(self) -> int:
        return len(self.answers)

    @property
    def progress_percent(self) -> int:
        if self.total_questions == 0:
            return 0
        return int((self.answered_count / self.total_questions) * 100)
