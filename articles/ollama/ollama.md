---
title: Ollama
summary: 在自己電腦上下載與執行開源大語言模型的工具，附 REST API，也能串接 Claude Code 等代理
discovered: 2026-09-24
repo: ollama/ollama
homepage: https://ollama.com
tags: [golang, ai, cli-tools, self-hosted, stable]
rating: 必備
source: 其他
---
# Ollama

## 📌 項目簡介

Ollama 讓使用者在自己的電腦上下載並執行開源大語言模型，例如 Gemma、Qwen、DeepSeek、gpt-oss、Llama 與 Mistral。它把模型下載、量化格式、GPU 偵測與推論伺服器包成一個程式，一行指令就能開始對話，並在 `localhost:11434` 提供 REST API 給其他應用程式呼叫。本機模式下提示與資料不離開電腦；另有需要登入帳號的雲端模型，可在本機跑不動大模型時改用。

## ✨ 主要功能

- **核心特色**：
  - 模型管理：`ollama pull` 下載、`ollama run` 執行；模型清單在 ollama.com/library。
  - REST API：對話、生成、嵌入與模型管理；另相容部分 OpenAI API 與 Anthropic Messages API，現成的 SDK 與工具改個網址就能接上。
  - 官方 Python（`ollama-python`）與 JavaScript（`ollama-js`）函式庫。
  - `ollama launch` 一行接上 Claude Code、Codex、Copilot CLI、OpenCode 等程式設計代理，改用 Ollama 的模型。
  - 可匯入 GGUF 與 Safetensors 格式的模型，用 Modelfile 自訂系統提示與參數。
- **技術亮點**：以 Go 撰寫；推論後端以 llama.cpp 為主，Apple Silicon 另有 MLX runner。GPU 支援 NVIDIA（CUDA）、AMD（ROCm）、Apple（Metal），並預設啟用 Vulkan 支援更多顯示卡。
- **使用方式**：安裝後執行 `ollama`，依提示選擇本機模型或登入使用雲端模型；之後在終端機對話，或由其他程式呼叫 API。

## 🎯 使用場景

- **適用情況**：
  - 處理敏感資料，不想把內容送到雲端 AI 服務。
  - 開發 AI 應用時想要免費、可離線的本機模型做原型與測試。
  - 讓 Open WebUI、LobeHub 這類聊天介面，或程式設計代理改用本機模型。
- **目標用戶**：開發者、研究人員、重視隱私的使用者、想實驗各種開源模型的學習者。
- **實際應用**：在筆電上跑小型模型做文件摘要；在有 GPU 的主機跑 Ollama，讓區網內其他服務透過 API 共用。

## ⚖️ 優劣分析

**優點**

- 安裝與上手成本低：一個安裝檔或一行腳本，一行指令就能跑模型。
- 本機推論沒有使用費，關閉雲端功能後可完全在本機運作。
- 生態系廣：README 列出大量社群整合，多數本機 AI 工具都內建 Ollama 支援。
- 發版頻繁，新的開源模型通常很快就能在模型庫找到。

**限制**

- 大模型需要大量記憶體與 GPU；硬體不足時只能跑小模型或量化版本，品質與速度都會打折。
- 開源模型在部分任務上仍不如頂尖的商業模型。
- 雲端模型需要帳號，推論在 Ollama 的伺服器上進行，不再是「資料不離開本機」；要完全本機運作需設定 `OLLAMA_NO_CLOUD=1` 或 `disable_ollama_cloud`。
- 匯入 GGUF 時不會替你量化，需先用 llama.cpp 等工具量化好。
- 定位是單機推論；高併發的正式服務通常改用 vLLM 這類伺服器（依定位推論，未實測）。

**替代方案**

- **LM Studio**：圖形介面為主的本機模型工具，適合不想用命令列的人（未實測）。
- **llama.cpp**：Ollama 的推論後端，可直接使用以取得更細的控制，但設定較繁瑣。
- **vLLM**：面向 GPU 伺服器的高吞吐推論引擎，適合正式環境的大量請求（未實測）。
- **GPT4All**：桌面聊天應用，內建本機模型與文件問答（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - macOS、Linux：`curl -fsSL https://ollama.com/install.sh | sh`，或下載 macOS 的 `Ollama.dmg`。
  - Windows：`irm https://ollama.com/install.ps1 | iex`，或下載 `OllamaSetup.exe`；需要 Windows 10 22H2 以上。
  - Docker：官方映像檔 `ollama/ollama`。
  - 套件管理器：Homebrew 的 `ollama` formula、winget 的 `Ollama.Ollama`。
  - macOS 的 Intel 機種只能用 CPU 推論。
- **文檔品質**：docs.ollama.com 涵蓋 CLI、REST API、Modelfile、GPU 設定與各平台說明，FAQ 回答常見的網路與儲存位置問題。內容齊全且有條理。
- **社群活躍度**：
  - 數百名貢獻者，最近一個月內發布多個正式版。
  - 有 Discord、Reddit 的 r/ollama 等社群管道。
  - README 的社群整合清單涵蓋網頁介面、桌面應用、函式庫與外掛。
- **授權條款**：MIT。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 模型管理、API、相容層、GPU 支援與代理整合都齊全 |
| 易用性 | 5 | 一行安裝、一行執行，預設值就能用 |
| 文檔品質 | 4 | 官方文件完整；進階調校仍要查 FAQ 與 issue |
| 社群活躍度 | 5 | 發版頻繁，第三方整合非常多 |
| 長期前景 | 5 | 已是本機 LLM 的事實標準；雲端服務提供營收來源 |

- **推薦指數**：必備。在本機執行開源模型時，Ollama 是安裝最簡單、生態系最廣的選擇，多數本機 AI 工具都以它為預設後端。要注意雲端模型會把資料送出本機，重視隱私時應關閉雲端功能。
- **適合對象**：想在自己電腦上用開源模型的開發者，以及要替應用程式或代理接上本機模型的人。

## 🔗 參考來源

- [GitHub repo](https://github.com/ollama/ollama)
- [README](https://github.com/ollama/ollama#readme)
- [官方網站](https://ollama.com)
- [官方文件](https://docs.ollama.com)
- [GPU 支援說明](https://docs.ollama.com/gpu)
- [匯入模型](https://docs.ollama.com/import)
- [雲端模型](https://docs.ollama.com/cloud)
- [FAQ（關閉雲端功能）](https://docs.ollama.com/faq)
- [v0.40.19 release notes](https://github.com/ollama/ollama/releases/tag/v0.40.19)
