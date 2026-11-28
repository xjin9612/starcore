---
title: AI Agents for Beginners
summary: 微軟的免費 AI 代理入門課程，18 堂課從概念、設計模式到部署與安全，附 Python 範例與影片
discovered: 2026-01-27
repo: microsoft/ai-agents-for-beginners
tags: [python, ai, learning, resources, stable]
rating: 推薦
source: 其他
---
# AI Agents for Beginners

## 📌 項目簡介

AI Agents for Beginners 是微軟推出的免費 AI 代理入門課程，共 18 堂課，從「什麼是代理」講到設計模式、多代理協作、正式環境部署與安全。每堂課有文字教材、Python 範例，前段課程另有短片。範例使用 Microsoft Agent Framework（MAF）搭配 Microsoft Foundry Agent Service，適合想從零開始、系統化學習代理開發的人。課程有 50 多種語言的翻譯，包含台灣繁體中文。

## ✨ 主要功能

- **核心特色**：
  - 課程大綱：代理簡介與使用案例、代理框架、設計模式、工具使用、Agentic RAG、可信任的代理、規劃、多代理、後設認知、正式環境、代理協定（MCP、A2A、NLWeb）、Context Engineering、代理記憶、Microsoft Agent Framework、電腦操作代理（Browser Use）、可擴展的部署、本機代理、代理安全。
  - 每堂課獨立，可以從任何一課開始。
  - 第 1 到 13 課附影片；後面幾課只有文字與程式碼。
  - 第 17 課用 Foundry Local 加 Qwen 在本機執行代理，不呼叫雲端模型。
- **技術亮點**：範例以 Jupyter Notebook 呈現，透過 `az login` 以 Entra ID 免金鑰認證。部分範例也能改接 MiniMax 等 OpenAI 相容的供應商。翻譯由 Co-op Translator 自動維護。
- **使用方式**：fork 或 clone repo，安裝 Python 3.12 以上與 `requirements.txt`，在 Microsoft Foundry 建立專案、部署模型，把端點寫進 `.env` 後執行各課的 notebook。也可以用 GitHub Codespaces。

## 🎯 使用場景

- **適用情況**：
  - 對 AI 代理有興趣，但不知道從哪裡開始。
  - 想有系統地了解代理的設計模式，而不只是學某個框架的 API。
  - 團隊打算採用微軟的代理技術，需要共同的入門教材。
- **目標用戶**：有基本 Python 能力的開發者；想了解 Microsoft Agent Framework 與 Foundry 的人。
- **實際應用**：團隊讀書會按課進行，每週一課並實作範例；或挑工具使用、RAG、多代理等單課補足特定概念。

## ⚖️ 優劣分析

**優點**

- 微軟官方維護，結構清楚，從概念到正式環境與安全都有涵蓋。
- 完全免費，MIT 授權。
- 課程內容跟上新主題，例如 MCP、A2A、Context Engineering、代理記憶與電腦操作代理。
- 多語言翻譯完整，有台灣繁體中文版本。
- 有 Microsoft Foundry Discord 可以提問。

**限制**

- 偏重微軟生態系：範例以 MAF 與 Microsoft Foundry 為主，其他框架著墨不多。
- 完整執行範例需要 Azure 訂閱與 Azure CLI；雖然部分範例可改接其他 OpenAI 相容供應商，但不是每課都支援。
- 後段課程沒有影片，深度也不一。
- repo 含 50 多種語言的翻譯，完整 clone 很大；README 建議用 sparse checkout 排除翻譯。

**替代方案**

- **Generative AI for Beginners**：同系列的生成式 AI 入門課，官方建議初學者先上這門。
- **Awesome LLM Apps**：大量可執行的代理與 RAG 範例，適合邊做邊學，但沒有系統化的課程結構。
- **各框架的官方教學**：例如 LangGraph、OpenAI Agents SDK 的文件，適合已決定框架的人（未實測）。

## 🛠️ 項目支援

- **安裝方式**：不需安裝。需要 Python 3.12 以上、Azure CLI 與 Azure 訂閱；`pip install -r requirements.txt` 後依「Course Setup」設定 Microsoft Foundry 專案與 `.env`。第 5、16 課預設用記憶體內的知識庫，不必另建 Azure AI Search。
- **文檔品質**：每課有詳細的 README 與程式碼，Course Setup 逐步說明環境設定與認證方式。
- **社群活躍度**：上百名貢獻者，最近一個月內持續合併 PR；沒有 release，以 main 分支為準。
- **授權條款**：MIT。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 18 堂課涵蓋概念到部署與安全；框架選擇集中在微軟 |
| 易用性 | 4 | 結構清楚、可單課學習；需要 Azure 環境 |
| 文檔品質 | 5 | 每課有完整教材與範例，並有多國語言翻譯 |
| 社群活躍度 | 4 | 持續更新與修正；提問集中在 Discord |
| 長期前景 | 4 | 微軟持續維護，但內容會跟著微軟產品線調整 |

- **推薦指數**：推薦。系統化學習 AI 代理最完整的免費課程之一，概念部分與框架無關，誰都適用。實作部分綁定微軟生態系，使用其他平台的人要自己轉換。
- **適合對象**：有 Python 基礎、想系統性入門 AI 代理的開發者，尤其是會使用微軟技術棧的人。

## 🔗 參考來源

- [GitHub repo](https://github.com/microsoft/ai-agents-for-beginners)
- [README](https://github.com/microsoft/ai-agents-for-beginners#readme)
- [Course Setup](https://github.com/microsoft/ai-agents-for-beginners/blob/main/00-course-setup/README.md)
- [第 17 課：本機 AI 代理](https://github.com/microsoft/ai-agents-for-beginners/blob/main/17-creating-local-ai-agents/README.md)
- [台灣繁體中文翻譯](https://github.com/microsoft/ai-agents-for-beginners/blob/main/translations/zh-TW/README.md)
- [Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/overview/)
- [Generative AI for Beginners](https://aka.ms/genai-beginners)
