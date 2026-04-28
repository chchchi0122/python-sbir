# Python SBIR Reference

這個資料夾提供一套 Python 版的 SBIR 問答與文件生成骨架，目的不是重做整個 Codex，
而是把你已經驗證可行的 SBIR 流程整理成可獨立演化的參考實作。

目前包含：

- 問題題庫載入
- 狀態儲存與回復
- 問答進度追蹤
- 以模板生成 proposal
- 可插拔 LLM provider
- 預設支援 Ollama
- 簡單 CLI 測試流程

## 執行方式

```powershell
cd c:\Users\User\codex\python_code
$env:PYTHONUTF8=1
python -m sbir.cli start --phase phase1
python -m sbir.cli answer --question-id company_name --answer "蜀漢股份有限公司"
python -m sbir.cli progress
python -m sbir.cli generate
python -m sbir.cli export --output output\phase1_proposal.md
python -m sbir.cli draft-section --section-name "市場分析與商業模式"
```

預設狀態會寫到 `python_code\.sbir_state\proposal_state.json`。

## Ollama

預設 LLM provider 是 `Ollama`，預設模型是 `qwen2.5:7b`。
這個選擇的理由是中文能力與指令理解相對平衡，而且比更大的模型更容易先跑起來。

建議設定：

```powershell
$env:SBIR_LLM_PROVIDER="ollama"
$env:SBIR_OLLAMA_MODEL="qwen2.5:7b"
$env:SBIR_OLLAMA_BASE_URL="http://127.0.0.1:11434"
```

如果你之後改在 remote 環境測，可以只換 `SBIR_OLLAMA_BASE_URL` 或模型名稱。

## 結構

- `sbir/models.py`: 資料結構
- `sbir/repository.py`: 題庫、模板、狀態存取
- `sbir/service.py`: 問答與生成邏輯
- `sbir/cli.py`: 命令列入口
- `sbir/data/`: 題庫與模板
