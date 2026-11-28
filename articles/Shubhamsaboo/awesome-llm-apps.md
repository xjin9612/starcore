---
title: Awesome LLM Apps
summary: 上百個開源的 AI 代理、代理技能與 RAG 應用範例，可直接複製執行，適合學習 LLM 應用開發
discovered: 2026-04-04
repo: Shubhamsaboo/awesome-llm-apps
tags: [python, ai, resources, learning, stable]
rating: 推薦
source: 其他
---
# Awesome LLM Apps

## 📌 項目簡介

Awesome LLM Apps 是 Shubham Saboo 維護的 LLM 應用範例集，收錄上百個開源的 AI 代理、代理技能與 RAG 應用。它和一般只列連結的 awesome 清單不同：多數範例的程式碼就放在 repo 裡，複製下來安裝相依套件就能執行。範例涵蓋 Claude、Gemini、GPT 等商業模型，以及 DeepSeek、Llama、Qwen 等開源模型，從單檔的入門代理到多代理團隊、語音代理與 MCP 代理都有。作者另在 Unwind AI 電子報發布逐步教學。

## ✨ 主要功能

- **核心特色**：
  - 依類別整理：代理技能、獨立應用、入門代理、進階代理、常駐（排程）代理、多代理團隊、語音代理、生成式 UI、遊戲代理、MCP 代理、RAG、記憶、Chat with X、成本最佳化、微調、代理框架速成課。
  - 入門代理多為單檔程式，只需一把 API 金鑰。
  - 部分範例標明可用本機模型執行，例如以 Llama 3.2 加 Qdrant 做的本機 RAG。
  - 代理技能可用 `npx skills add <網址>` 裝進 Claude Code、Codex、Cursor 等助手。
- **技術亮點**：以 Python 為主，常見框架包含 OpenAI Agents SDK、Google ADK、LangGraph、CrewAI、AG2、Pydantic AI，介面多用 Streamlit。框架速成課涵蓋 Google ADK 與 OpenAI Agents SDK 的工具、記憶、多代理與評估。
- **使用方式**：`git clone` 後進入範例目錄，`pip install -r requirements.txt`，再依該範例的 README 執行（多數是 `streamlit run`）。

## 🎯 使用場景

- **適用情況**：
  - 想學 RAG 或代理開發，需要可執行、可改的完整範例。
  - 評估某個框架或模型時，想先看別人怎麼用。
  - 找 AI 應用的點子或專案起點。
- **目標用戶**：入門到中階的 AI 應用開發者、學生、想了解 LLM 能做什麼的產品經理與創業者。
- **實際應用**：從「Chat with PDF」範例開始改成公司內部文件問答；參考多代理團隊範例設計自己的工作流程。

## ⚖️ 優劣分析

**優點**

- 範例數量多、類型廣，從入門到進階都有。
- 程式碼放在 repo 內，不是外部連結，可直接執行與修改。
- 涵蓋多家模型與多個代理框架，方便比較。
- 持續新增範例，跟上 MCP、代理技能、生成式 UI 等新主題。
- Apache-2.0 授權，README 明說可以拿去商用。

**限制**

- 多數範例要呼叫商業模型的 API，會產生費用。
- 範例品質與維護程度不一：早期範例使用 GPT-4o、Llama 3 等較舊的模型，套件版本不一定跟上。README 稱每個範例都經過端對端測試（未實測）。
- 範例偏向展示用途，正式上線還需要補上錯誤處理、權限與監控（依範例規模推論）。
- 需要基本的 Python 與套件管理能力。

**替代方案**

- **OpenAI Cookbook**：OpenAI 官方的範例與指南，深度較高但只聚焦 OpenAI。
- **Anthropic 官方 cookbook 與文件**：Claude 的官方範例。
- **LangChain 官方範例**：適合已決定使用 LangChain 生態的人。
- **AI Agents for Beginners**：微軟的系統化課程，適合想按部就班學概念的人。

## 🛠️ 項目支援

- **安裝方式**：不需安裝，`git clone` 整個 repo 後挑範例執行；每個範例有自己的 `requirements.txt` 與 README。代理技能用 `npx skills add` 個別安裝。
- **文檔品質**：主 README 是分類清楚的目錄，每個範例有簡短 README。詳細的逐步教學放在 Unwind AI 網站與電子報。
- **社群活躍度**：上百名貢獻者，main 分支持續更新；沒有 release，直接以 main 分支為準。
- **授權條款**：Apache-2.0。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 範例類型非常廣；各範例深度不一 |
| 易用性 | 4 | clone 後照 README 執行即可；需自備 API 金鑰 |
| 文檔品質 | 3 | 目錄清楚，但個別範例說明簡短，教學在外部電子報 |
| 社群活躍度 | 5 | 更新頻繁、貢獻者多 |
| 長期前景 | 4 | 持續跟進新技術；舊範例的維護是隱憂 |

- **推薦指數**：推薦。想動手學 LLM 應用開發時，這是範例最多、最容易直接跑起來的集合之一。把它當作學習與找靈感的起點，不要直接當作正式產品的程式碼。
- **適合對象**：想透過實作學 RAG 與 AI 代理的開發者與學生。

## 🔗 參考來源

- [GitHub repo](https://github.com/Shubhamsaboo/awesome-llm-apps)
- [README](https://github.com/Shubhamsaboo/awesome-llm-apps#readme)
- [Unwind AI（作者的教學電子報）](https://www.theunwindai.com)
- [LICENSE](https://github.com/Shubhamsaboo/awesome-llm-apps/blob/main/LICENSE)
