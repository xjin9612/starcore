---
title: Whisper
summary: OpenAI 開源的多語言語音辨識模型與 Python 參考實作，可在本機轉錄、翻譯成英文與辨識語言
discovered: 2026-11-28
repo: openai/whisper
tags: [python, ai, cli-tools, self-hosted, stable]
rating: 推薦
source: 社群
---
# Whisper

## 📌 項目簡介

Whisper 是 OpenAI 開源的通用語音辨識模型，這個 repo 是它的官方 Python 參考實作與模型權重下載入口。模型以 68 萬小時的網路音訊訓練，一個模型就能做多語言轉錄、翻譯成英文與語言辨識。程式碼與權重都是 MIT 授權，能在自己的電腦上離線轉錄，不必把錄音上傳到雲端服務。實務上要在本機跑得更快或更省資源，多半改用以同一組權重為基礎的 faster-whisper 或 whisper.cpp。

## ✨ 主要功能

- **核心特色**：
  - 多語言語音轉文字，可自動辨識語言，也能用 `--language` 指定。
  - 把非英語語音翻譯成英文（`--task translate`）。
  - 輸出 txt、vtt、srt、tsv、json；JSONL 格式已合併進主線，最新的正式版尚未包含。
  - 實驗性的單字級時間戳（`--word_timestamps`）。
- **技術亮點**：
  - Transformer 序列到序列架構，用特殊 token 指定任務，一個模型取代傳統語音流程的多個階段。
  - 依 PyTorch 執行，以 30 秒滑動視窗處理整個音檔。
  - 模型分 tiny、base、small、medium、large、turbo 六種大小；前四種另有只支援英語的 `.en` 版本。
  - 最新的模型是 2024 年 9 月加入的 `turbo`（`large-v3-turbo`），是 `large-v3` 的加速版。README 標示它約需 6 GB VRAM，速度約為 large 的 8 倍，準確度略降；這是官方在 A100 上轉錄英語的相對數字。
- **使用方式**：命令列執行 `whisper audio.mp3 --model turbo`，或在 Python 中 `whisper.load_model("turbo")` 後呼叫 `transcribe()`。第一次使用時會下載模型權重。

## 🎯 使用場景

- **適用情況**：
  - 錄音含敏感內容，不想上傳到雲端轉錄服務。
  - 大量轉錄講座、訪談、Podcast，想省下按分鐘計費的費用。
  - 替影片產生 srt 或 vtt 字幕。
  - 研究或比較語音辨識模型，需要官方的基準實作。
- **目標用戶**：需要本機轉錄的開發者、研究人員、內容創作者、重視隱私的使用者。
- **實際應用**：用 yt-dlp 抽出講座音訊後交給 Whisper 產生逐字稿；在有 GPU 的主機批次替影片庫產生字幕。

## ⚖️ 優劣分析

**優點**

- 程式碼與模型權重都是 MIT 授權，可離線、可商用。
- 單一模型涵蓋轉錄、翻譯與語言辨識，安裝後一行指令就能用。
- 是官方參考實作，第三方實作都以它的權重與行為為基準。
- 有論文與 model card，訓練資料與已知限制都有說明。

**限制**

- 維護步調慢：最新正式版是 2025 年 6 月的 v20250625；2026 年只有零星的修正與 CI 調整。repo 關閉了 Issues，改用 Discussions，open PR 接近兩百個。
- 速度與記憶體：參考實作以 PyTorch 執行，在 CPU 上偏慢；large 約需 10 GB VRAM。
- 語言表現不均：model card 說明模型只在約 10 種語言有強的辨識結果，資料少的語言準確度較低。
- 幻覺與重複：model card 指出模型可能輸出音訊中沒有的內容，或產生重複文字。
- `turbo` 不支援翻譯：指定 `--task translate` 時仍輸出原語言，翻譯要改用 medium 或 large。
- 沒有內建講者辨識（diarization）與即時轉錄；model card 說明模型不能直接用於即時轉錄。
- 需要系統安裝 ffmpeg；平台沒有 tiktoken 的預編譯套件時還需要 Rust。
- 文件數字不一致：turbo 的參數量在 README 寫 809 M，在 model card 寫 798 M，以哪個為準不確定。
- 語言數：model card 說訓練資料含英語與另外 98 種語言；程式碼的語言清單另有粵語（`yue`），哪些模型支援粵語，文件沒有寫明。
- OpenAI API 上的 `whisper-1` 已列為 deprecated，預定 2027-02-26 停用，官方建議改用 `gpt-transcribe` 等新模型。這不影響開源權重的本機使用；新的轉錄模型沒有開源。

**替代方案**

- **faster-whisper（SYSTRAN）**：用 CTranslate2 重新實作推論，可 8-bit 量化，內建 Silero VAD 過濾無聲段落，也支援批次轉錄。用 PyAV 解碼音訊，不需系統安裝 ffmpeg；GPU 需要 CUDA 12 與 cuDNN 9。README 的 benchmark：
  - 條件：13 分鐘音訊、beam size 5；對照 openai/whisper v20240930 與 faster-whisper v1.1.0。
  - GPU（RTX 3070 Ti 8GB、large-v2、fp16）：openai/whisper 2m23s，faster-whisper 1m03s，`batch_size=8` 時 17s。
  - CPU（i7-12700K 8 執行緒、small、fp32）：openai/whisper 6m58s，faster-whisper 2m37s。
  - 以上是專案自己公布的數字，未實測。
- **whisper.cpp（ggml-org）**：C/C++ 實作，不依賴 Python 與 PyTorch。支援整數量化、Apple Silicon 的 Metal 與 Core ML、CUDA、Vulkan、ROCm、OpenVINO 與 VAD，也能跑在 iOS、Android、WebAssembly 與 Raspberry Pi。模型要先轉成 ggml 格式。適合嵌入應用程式或沒有 NVIDIA GPU 的電腦（依 README 推論，未實測）。
- **WhisperX**：以 faster-whisper 為基礎，加上 wav2vec2 對齊的單字時間戳，以及以 pyannote-audio 做的講者辨識，BSD-2-Clause（未實測）。
- **OpenAI API**：不想自己準備硬體時可用雲端轉錄，按用量計費，單檔上限 25 MB；錄音會上傳到 OpenAI。

## 🛠️ 項目支援

- **安裝方式**：
  - `pip install -U openai-whisper`，或從 GitHub 安裝最新 commit。
  - 系統需另外安裝 ffmpeg，例如 `apt install ffmpeg`、`brew install ffmpeg`、`choco install ffmpeg`、`scoop install ffmpeg`。
  - 要用 GPU 時需先裝好對應 CUDA 的 PyTorch（依 PyTorch 安裝方式推論，未實測）。
- **文檔品質**：README 精簡，涵蓋安裝、模型表、命令列與 Python 用法；細節要看 `whisper --help`、論文與 model card。沒有獨立的文件網站。
- **社群活躍度**：
  - 官方 repo 開發幾乎停滯，貢獻者不到一百名，PR 長期積壓。
  - 生態系很活躍：faster-whisper、whisper.cpp、WhisperX 都在 2026 年 11 月有更新，whisper.cpp 在 2026-11-23 發布 v1.9.6。
- **授權條款**：MIT（程式碼與模型權重）。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 轉錄、翻譯、語言辨識與字幕輸出齊全；缺講者辨識與即時轉錄 |
| 易用性 | 4 | pip 安裝、一行指令；需裝 ffmpeg，CPU 上偏慢 |
| 文檔品質 | 4 | README、論文與 model card 清楚；進階用法要讀原始碼 |
| 社群活躍度 | 3 | 官方 repo 更新稀少；第三方生態系活躍 |
| 長期前景 | 3 | 權重仍是開源語音辨識的基準；OpenAI 的新模型只在 API 提供 |

- **推薦指數**：推薦。Whisper 是開源語音辨識的基準模型，權重 MIT 授權、多語言、可離線。官方實作適合入門、研究與小量轉錄；大量或要求速度時，建議直接用 faster-whisper 或 whisper.cpp 跑同一組權重。
- **適合對象**：想在本機轉錄或產生字幕的使用者，以及要研究或整合語音辨識模型的開發者。

## 🔗 參考來源

- [GitHub repo](https://github.com/openai/whisper)
- [README](https://github.com/openai/whisper#readme)
- [Model card](https://github.com/openai/whisper/blob/main/model-card.md)
- [論文：Robust Speech Recognition via Large-Scale Weak Supervision](https://arxiv.org/abs/2212.04356)
- [tokenizer.py（語言清單）](https://github.com/openai/whisper/blob/main/whisper/tokenizer.py)
- [v20250625 release](https://github.com/openai/whisper/releases/tag/v20250625)
- [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper)
- [ggml-org/whisper.cpp](https://github.com/ggml-org/whisper.cpp)
- [m-bain/whisperX](https://github.com/m-bain/whisperX)
- [OpenAI 語音轉文字文件](https://developers.openai.com/api/docs/guides/speech-to-text)
- [OpenAI 模型停用時程](https://developers.openai.com/api/docs/deprecations)
