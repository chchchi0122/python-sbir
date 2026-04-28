from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .models import ProposalState, Question, QuestionSet


class FileRepository:
    def __init__(self, base_dir: Path | None = None) -> None:
        self.base_dir = base_dir or Path(__file__).resolve().parent
        self.data_dir = self.base_dir / "data"
        self.state_dir = self.base_dir.parent / ".sbir_state"
        self.state_file = self.state_dir / "proposal_state.json"

    def load_questions(self) -> QuestionSet:
        payload = json.loads((self.data_dir / "questions.json").read_text(encoding="utf-8"))
        questions = [Question(**question) for question in payload["questions"]]
        return QuestionSet(metadata=payload["metadata"], questions=questions)

    def load_template(self, phase: str) -> str:
        template_path = self.data_dir / f"template_{phase}.md"
        return template_path.read_text(encoding="utf-8")

    def save_state(self, state: ProposalState) -> None:
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.state_file.write_text(
            json.dumps(asdict(state), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load_state(self) -> ProposalState:
        payload = json.loads(self.state_file.read_text(encoding="utf-8"))
        return ProposalState(**payload)

    def state_exists(self) -> bool:
        return self.state_file.exists()
