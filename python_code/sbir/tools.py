from __future__ import annotations

import json
from typing import Any, Callable

def search_sbir_knowledge(query: str) -> str:
    """Search the SBIR knowledge base for answers regarding rules, formats, and tips."""
    # Mock implementation for now, in a real scenario this calls the sbir-grants MCP server
    return f"Mock search result for '{query}': SBIR Phase 1 補助金上限為 100 萬，重點在於可行性評估與概念驗證。"

def calculate_roi(investment: float, return_val: float) -> str:
    """Calculate the return on investment (ROI) for the project."""
    if investment == 0:
        return "Investment cannot be zero."
    roi = ((return_val - investment) / investment) * 100
    return f"The calculated ROI is {roi:.2f}%"

AVAILABLE_TOOLS = {
    "search_sbir_knowledge": search_sbir_knowledge,
    "calculate_roi": calculate_roi,
}

OLLAMA_TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "search_sbir_knowledge",
            "description": "搜尋台灣 SBIR 知識庫以獲取規定、格式和技巧等資訊",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜尋關鍵字"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_roi",
            "description": "計算專案的投資回報率 (ROI)",
            "parameters": {
                "type": "object",
                "properties": {
                    "investment": {
                        "type": "number",
                        "description": "總投資金額"
                    },
                    "return_val": {
                        "type": "number",
                        "description": "預期總回報金額"
                    }
                },
                "required": ["investment", "return_val"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "record_answer",
            "description": "當使用者回答了你詢問的表單問題時，必須呼叫此工具將使用者的答案記錄到系統資料庫中",
            "parameters": {
                "type": "object",
                "properties": {
                    "question_id": {
                        "type": "string",
                        "description": "對應的問題 ID (例如: company_name, project_name 等)"
                    },
                    "answer": {
                        "type": "string",
                        "description": "使用者回答的內容，請幫忙整理成通順的句子"
                    }
                },
                "required": ["question_id", "answer"]
            }
        }
    }
]
