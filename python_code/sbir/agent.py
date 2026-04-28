from __future__ import annotations

import json
from .models import Message
from .service import SbirProposalService
from .tools import AVAILABLE_TOOLS, OLLAMA_TOOL_DEFINITIONS

class SbirAgent:
    def __init__(self, service: SbirProposalService):
        self.service = service
        self.max_loops = 5
        self.system_prompt = "你是熟悉台灣經濟部 SBIR 申請的專業顧問。如果需要查資料或計算，請善用工具。只能回覆繁體中文。"

    def chat(self, user_input: str) -> str:
        state = self.service._require_state()
        
        # Add user message
        state.messages.append(Message(role="user", content=user_input))
        
        # Agent Loop
        loop_count = 0
        while loop_count < self.max_loops:
            loop_count += 1
            
            # 動態計算還沒回答的問題 (放在迴圈內，確保存檔後能抓到下一題)
            unanswered_questions = []
            for q in self.service.question_set.questions:
                if q.id not in state.answers:
                    unanswered_questions.append(q)
                    
            # 動態產生 System Prompt
            dynamic_system_prompt = self.system_prompt
            if unanswered_questions:
                next_q = unanswered_questions[0]
                dynamic_system_prompt += (
                    f"\n\n【核心任務】\n"
                    f"1. 如果使用者的訊息包含了某個欄位的答案，請務必第一時間使用系統內建的 function calling 機制呼叫 `record_answer` 工具進行存檔。\n"
                    f"2. 目前下一個需要收集的未填寫欄位是：「{next_q.id}」。\n"
                    f"3. 當你不需呼叫工具，準備給予最終回覆時，『務必』在文字最後明確向使用者提問：「{next_q.question}」。"
                )
            else:
                dynamic_system_prompt += "\n\n【核心任務】\n太棒了！所有問題都已回答完畢，請告訴使用者企劃書進度已達100%，可以使用 export 指令匯出了。"
                
            # 更新 System Message
            if not state.messages or state.messages[0].role != "system":
                state.messages.insert(0, Message(role="system", content=dynamic_system_prompt))
            else:
                state.messages[0].content = dynamic_system_prompt

            # Send to LLM
            response_msg = self.service.llm.chat(
                messages=state.messages, 
                tools=OLLAMA_TOOL_DEFINITIONS
            )
            
            state.messages.append(response_msg)
            
            if response_msg.tool_calls:
                # Execute tools
                for tc in response_msg.tool_calls:
                    func_name = tc.function.name
                    args = tc.function.arguments
                    
                    if func_name == "record_answer":
                        q_id = args.get("question_id", "")
                        ans = args.get("answer", "")
                        state.answers[q_id] = ans
                        
                        # 偷看下一題是什麼，塞在工具結果給 AI 提示
                        next_q_after_save = None
                        for q in self.service.question_set.questions:
                            if q.id not in state.answers:
                                next_q_after_save = q
                                break
                                
                        if next_q_after_save:
                            result = f"系統提示：已成功儲存 {q_id} = {ans}。請直接在回覆中，向使用者提問下一個問題：「{next_q_after_save.question}」"
                        else:
                            result = f"系統提示：已成功儲存 {q_id} = {ans}。目前所有問題已完成！"
                    elif func_name in AVAILABLE_TOOLS:
                        try:
                            result = AVAILABLE_TOOLS[func_name](**args)
                        except Exception as e:
                            result = f"Error executing tool {func_name}: {e}"
                        
                        # 維持知識庫搜尋的提問提示
                        if unanswered_questions:
                            result = str(result) + f"\n\n[系統內部強制指令：請整理上述資料，並在最後一句話提問：「{unanswered_questions[0].question}」]"
                    else:
                        result = f"Tool {func_name} not found."
                        
                    tool_msg = Message(
                        role="tool",
                        content=str(result),
                        tool_call_id=tc.id
                    )
                    state.messages.append(tool_msg)
                # Loop continues back to LLM with tool results
            else:
                # No more tools, we have a text response
                self.service.repository.save_state(state)
                return response_msg.content or ""
                
        self.service.repository.save_state(state)
        return "Agent reached maximum loops before completing the task."
