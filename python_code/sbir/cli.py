from __future__ import annotations

import argparse
import json

from .service import SbirProposalService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SBIR proposal generator reference CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    start_parser = subparsers.add_parser("start")
    start_parser.add_argument("--phase", default="phase1")

    answer_parser = subparsers.add_parser("answer")
    answer_parser.add_argument("--question-id", required=True)
    answer_parser.add_argument("--answer", required=True)

    subparsers.add_parser("progress")
    subparsers.add_parser("generate")

    export_parser = subparsers.add_parser("export")
    export_parser.add_argument("--output", required=True)

    draft_parser = subparsers.add_parser("draft-section")
    draft_parser.add_argument("--section-name", required=True)

    chat_parser = subparsers.add_parser("chat")
    chat_parser.add_argument("message", help="The message to send to the agent")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    service = SbirProposalService()

    if args.command == "start":
        result = service.start(phase=args.phase)
    elif args.command == "answer":
        result = service.save_answer(question_id=args.question_id, answer=args.answer)
    elif args.command == "progress":
        result = service.progress()
    elif args.command == "export":
        result = {"output": str(service.generate_to_file(args.output))}
    elif args.command == "draft-section":
        result = service.draft_section(section_name=args.section_name)
    elif args.command == "chat":
        from .agent import SbirAgent
        agent = SbirAgent(service)
        response = agent.chat(args.message)
        print(f"\n🤖 AI 顧問：\n{response}\n")
        return
    else:
        result = service.generate()

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
