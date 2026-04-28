from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from .llm.base import LlmProvider
from .llm.factory import build_llm_provider
from .models import ProposalState, Question
from .repository import FileRepository


class SbirProposalService:
    def __init__(
        self,
        repository: FileRepository | None = None,
        llm: LlmProvider | None = None,
    ) -> None:
        self.repository = repository or FileRepository()
        self.llm = llm if llm is not None else build_llm_provider()
        self.question_set = self.repository.load_questions()

    def start(self, phase: str = "phase1") -> dict[str, object]:
        state = ProposalState.new(
            phase=phase,
            total_questions=self.question_set.metadata["total_questions"],
        )
        self.repository.save_state(state)
        return self._question_payload(state, self.question_set.questions[0])

    def save_answer(self, question_id: str, answer: str) -> dict[str, object]:
        state = self._require_state()
        state.answers[question_id] = answer
        state.current_question = len(state.answers) + 1

        if state.current_question > state.total_questions:
            state.completed = True
            state.completed_at = ProposalState.new(state.phase, state.total_questions).started_at
            self.repository.save_state(state)
            return {
                "status": "completed",
                "answered": state.answered_count,
                "total": state.total_questions,
                "message": "所有問題都已回答，現在可以呼叫 generate() 產出 proposal。",
            }

        self.repository.save_state(state)
        next_question = self.question_set.questions[state.current_question - 1]
        return self._question_payload(state, next_question)

    def progress(self) -> dict[str, object]:
        state = self._require_state()
        question_index = {question.id: question for question in self.question_set.questions}
        answers = []
        for question_id, answer in state.answers.items():
            question = question_index.get(question_id)
            answers.append(
                {
                    "question_id": question_id,
                    "question": question.question if question else question_id,
                    "answer_preview": self._truncate(answer, 80),
                }
            )

        return {
            "phase": state.phase,
            "started_at": state.started_at,
            "answered": state.answered_count,
            "total": state.total_questions,
            "progress_percent": state.progress_percent,
            "completed": state.completed,
            "answers": answers,
        }

    def generate(self) -> dict[str, object]:
        state = self._require_state()
        if not state.completed:
            raise ValueError(
                f"尚未完成全部問題，當前進度 {state.answered_count}/{state.total_questions}。"
            )

        proposal = self.repository.load_template(state.phase)
        answers = dict(state.answers)
        solution_description = answers.get("solution_description", "").strip()
        problem_description = answers.get("problem_description", "").strip()

        answers.setdefault("project_title", self._project_title(solution_description))
        answers.setdefault("problem_summary", self._truncate(problem_description, 50))

        customer_validation = answers.get("customer_validation", "").strip()
        if customer_validation and customer_validation != "0":
            proposal = re.sub(
                r"\{\{#if customer_validation\}\}(.*?)\{\{/if\}\}",
                r"\1",
                proposal,
                flags=re.DOTALL,
            )
        else:
            proposal = re.sub(
                r"\{\{#if customer_validation\}\}.*?\{\{/if\}\}",
                "",
                proposal,
                flags=re.DOTALL,
            )

        for question_id, answer in answers.items():
            replacement = str(answer)
            proposal = proposal.replace(f"{{{{{question_id}}}}}", replacement)
            proposal = proposal.replace(f"{{{question_id}}}", replacement)

        proposal = re.sub(r"\{\{[^{}]+\}\}", "（待填寫）", proposal)
        proposal = re.sub(r"(?<!\{)\{[a-zA-Z0-9_]+\}(?!\})", "（待填寫）", proposal)

        return {
            "phase": state.phase,
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "proposal": proposal,
        }

    def generate_to_file(self, output_path: str | Path) -> Path:
        result = self.generate()
        destination = Path(output_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(result["proposal"], encoding="utf-8")
        return destination

    def draft_section(self, section_name: str) -> dict[str, object]:
        state = self._require_state()
        if self.llm is None:
            raise RuntimeError("LLM provider is disabled. Set SBIR_LLM_PROVIDER=ollama.")

        context_lines = []
        question_index = {question.id: question for question in self.question_set.questions}
        for question_id, answer in state.answers.items():
            question = question_index.get(question_id)
            label = question.question if question else question_id
            context_lines.append(f"- {label}: {answer}")

        prompt = (
            f"請根據以下 SBIR 問答資料，撰寫「{section_name}」章節草稿。\n"
            "要求：\n"
            "1. 使用繁體中文。\n"
            "2. 保持正式、可提交的 SBIR 計畫書語氣。\n"
            "3. 不要虛構沒有提供的公司事實；缺少資料處請明確標示為待補。\n"
            "4. 盡量量化效益、風險與商業價值。\n\n"
            "已知資料：\n"
            f"{chr(10).join(context_lines)}"
        )
        system_prompt = (
            "你是熟悉台灣經濟部 SBIR 申請書的專業顧問，"
            "擅長把零散問答整理成評審看得懂的正式章節。"
        )

        draft = self.llm.generate_text(prompt=prompt, system_prompt=system_prompt)
        return {
            "phase": state.phase,
            "section_name": section_name,
            "model_provider": type(self.llm).__name__,
            "draft": draft,
        }

    def _question_payload(self, state: ProposalState, question: Question) -> dict[str, object]:
        return {
            "status": "in_progress",
            "question_id": question.id,
            "category": question.category,
            "question": question.question,
            "placeholder": question.placeholder,
            "answered": state.answered_count,
            "total": state.total_questions,
            "progress_percent": state.progress_percent,
        }

    def _require_state(self) -> ProposalState:
        if not self.repository.state_exists():
            raise FileNotFoundError("尚未建立 proposal state，請先呼叫 start()。")
        return self.repository.load_state()

    @staticmethod
    def _project_title(solution_description: str) -> str:
        if not solution_description:
            return "SBIR 計畫"
        return SbirProposalService._truncate(solution_description, 30)

    @staticmethod
    def _truncate(value: str, limit: int) -> str:
        if len(value) <= limit:
            return value
        return f"{value[:limit]}..."
