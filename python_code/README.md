# Python SBIR Agent Framework

這是一個基於 Python 開發的 **SBIR 計畫書 AI 顧問框架**。
它並非單純的問卷表單，而是一個具備「對話記憶」與「外部工具調用 (Tool Calling)」能力的 **Agentic (代理) 架構**。

透過這個框架，AI 能夠與使用者進行多輪對話、理解上下文，並能在需要時自主呼叫知識庫工具（例如搜尋 SBIR 規定、試算投資報酬率）來輔助生成計畫書。

## 🌟 核心特色

1. **對話記憶 (Message History)**：自動將您的對話上下文保存在本地狀態檔，AI 記得您前幾分鐘說過的資訊。
2. **工具調用 (Tool Calling / ReAct Loop)**：內建 `SbirAgent` 迴圈，允許 AI 自主判斷何時該呼叫 Python 函式（如查資料、算數學）。
3. **前端解耦 (API Ready)**：核心邏輯與命令列 (CLI) 完全解耦，非常適合未來包裝成 FastAPI 或 Flask 作為 Web SaaS 後端。
4. **SBIR 文件自動生成**：將對話內容與內建的 Phase 1 計畫書 Markdown 模板結合，自動產出格式正確的初稿。

---

## 🛠️ 運行必備條件與硬體建議 (Dependencies & Hardware)

要讓這個 Agent 正常運作，您**必須**在背景運行大型語言模型伺服器：

1. **安裝 Ollama**：請確保您的電腦或伺服器上已安裝 [Ollama](https://ollama.com/) 並正在運行 (`http://127.0.0.1:11434`)。
2. **下載支援 Tool Calling 的模型**：
   這個專案採用了業界標準的 **JSON Function Calling (工具調用)** 架構。這對模型的邏輯推理能力要求極高。
   
   ⚠️ **【強烈硬體與模型建議】** ⚠️
   - **不建議使用 7B 以下的微型模型** (例如 `qwen2.5:7b`)：小模型在處理「對話」與「輸出工具 JSON 格式」的雙重任務時，極易發生注意力漂移 (Attention Drift)，導致它假裝呼叫工具但其實只是印出純文字，造成進度卡死。
   - **推薦本地模型**：如果您有足夠的 RAM (至少 16GB~32GB) 與 VRAM，強烈建議使用 `qwen2.5:14b`、`qwen2.5:32b` 或 `llama3.1:8b` 等對工具呼叫有特別優化的中大型模型。
   - **企業級應用**：若是未來要推上線，建議將 `llm/factory.py` 抽換為呼叫 OpenAI API (`gpt-4o`) 或 Anthropic API (`claude-3-5-sonnet`)，原本的架構即可 100% 穩定發揮。

   *(測試用指令)*
   ```powershell
   ollama pull qwen2.5:14b
   ```

---

## 🚀 快速上手 (Quick Start)

### 1. 環境設定
打開您的終端機 (PowerShell)，進入專案目錄並設定環境變數：

```powershell
cd c:\Users\User\codex\python_code
$env:PYTHONUTF8=1
$env:SBIR_LLM_PROVIDER="ollama"
$env:SBIR_OLLAMA_MODEL="qwen2.5:14b"  # <--- 請替換為您下載的較大模型
$env:SBIR_OLLAMA_BASE_URL="http://127.0.0.1:11434"
```

### 2. 開始與 AI 顧問對話 (Chat 模式)
這也是本框架最強大的功能，您可以自由與它對話：

```powershell
# 測試自由對話與知識庫搜尋工具
python -m sbir.cli chat "你好，我是新創公司老闆，請問有什麼要注意的技巧嗎？請幫我搜尋知識庫。"

# 測試上下文記憶與數學工具
python -m sbir.cli chat "承上題，那如果我預計投資100萬，預期回報350萬，請幫我算一下 ROI"
```
*(注意：所有的對話歷史都會自動存檔至 `python_code\.sbir_state\proposal_state.json`)*

### 3. 傳統引導模式與文件生成
如果您想走傳統的按部就班模式，也可以使用以下指令：

```powershell
# 1. 建立新的計畫狀態
python -m sbir.cli start --phase phase1

# 2. 針對特定問題回答
python -m sbir.cli answer --question-id company_name --answer "蜀漢股份有限公司"

# 3. 產生完整的計畫書草稿 (Markdown格式)
python -m sbir.cli export --output output\phase1_proposal.md
```

---

## 📂 程式碼結構

- `sbir/agent.py`: **[核心]** 定義了 Agent 迴圈 (ReAct)，處理對話邏輯與工具觸發。
- `sbir/tools.py`: **[核心]** 定義了給 AI 呼叫的工具 (Tools) 介面。
- `sbir/models.py`: 資料結構（包含 `Message`, `ToolCall` 等支援上下文記憶的結構）。
- `sbir/llm/`: 負責與 Ollama 溝通，轉換對話歷史並處理 Tool Calls 的回傳。
- `sbir/service.py`: 管理狀態 (State) 存取與文件生成的邏輯。
- `sbir/cli.py`: 命令列指令介面 (CLI)。
- `sbir/data/`: 存放題庫與 Markdown 企劃書模板。

## 🌐 未來網頁串接建議

如果您要將此專案作為網頁後台：
1. 建立一個 `app.py` 載入 FastAPI。
2. 開設一個 `POST /chat` 的端點，接收使用者的 JSON 訊息。
3. 在該端點中呼叫 `agent.chat(user_input)`，再將結果回傳給前端。
4. （進階）修改 `repository.py` 以支援多使用者 Token（例如：根據 session_id 寫入不同的 JSON 檔案或存入資料庫）。
