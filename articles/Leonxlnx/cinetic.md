---
title: Cinetic
summary: 讓 coding agent 依一段需求製作產品發表影片與動態設計的 skill，交付影片與可修改的原始碼
discovered: 2026-12-22
repo: Leonxlnx/cinetic
tags: [python, agent-skills, ai, design]
rating: 參考
source: starstrata
---
# Cinetic

## 📌 項目簡介

Cinetic 是給 coding agent 用的動態設計 skill。使用者提供一段需求，例如產品發表、功能展示或解說主題，agent 就依它的指引寫腳本、做動畫、配樂並檢查成品，最後交付影片與可修改的原始碼。它處理的是「agent 會寫動畫程式，但做出來的影片缺乏節奏與剪輯判斷」的問題。第 3 版的主體是 Cinetic Studio，包含導演指引與一組 Python 工具；第 2 版的 Remotion 工具組仍保留給既有專案使用。

## ✨ 主要功能

- **核心特色**：
  - 依影片類型選擇做法：產品發表、功能更新、視覺文章、操作示範各有不同的敘事方式與建議長度。
  - 導演指引具體：開頭兩秒就要有與主題相關的變化、靜音也要看得懂、一次只讓觀眾讀一個地方。
  - 先試聽配樂再定剪輯，並要求記錄每個錄音的授權與出處。
  - 完成後從匯出的檔案檢查影格數、色彩、聲音與節奏，不只看原始專案。
- **技術亮點**：
  - Studio 的工具以 Python、Skia 與 FFmpeg 在本機算圖，導演指引也能搭配其他 renderer。
  - 附八種合成效果、文字排版與動態量測、節奏分析，以及並排比較兩段畫面的本機網頁。
  - 預設輸出 1920 × 1080、60 fps，可在需求中指定其他尺寸與長度。
- **使用方式**：安裝 skill 後，在需求中寫 `Use $cinetic-studio to make a 20-second feature film for …`，並說明產品、受眾與想呈現的重點。`examples/` 有可以直接修改的範例。

## 🎯 使用場景

- **適用情況**：
  - 要替產品發表或功能更新做短片，但沒有動態設計師。
  - 想用程式碼管理影片，方便改文字、換配色後重新輸出。
  - 想學習如何把創作判斷寫成 agent 能執行的指引。
- **目標用戶**：獨立開發者、小型產品團隊，以及研究 agent skill 寫法的人。
- **實際應用**：
  - 為新功能製作 20 秒左右、含配樂與音效的展示影片。
  - 用動畫解釋一個概念，讓觀眾靜音也能看懂。

## ⚖️ 優劣分析

**優點**

- 涵蓋腳本、動畫、聲音到成品檢查，不只是一組動畫元件。
- 交付可修改的原始碼，之後調整不必重做。
- 第 3 版不依賴特定影片框架。
- 評測文件連不利的結果也公開。
- MIT 授權。

**限制**

- 第 3 版沒有公開的影片品質評測。舊版（0.1 到 1.0）的中立盲測 23 場只贏 7 場，製作時間與 token 約為對照組的 3 倍。
- 中文支援有缺口：沒有空格的中文句子無法分組製作動畫，閱讀速度檢查也會略過中文字幕。前者已有修正 PR，尚未合併。
- Windows 上，檔名含中文等字元時，部分腳本會在輸出階段出錯，修正 PR 尚未合併。
- 幾乎由作者一人開發，三個月內從 1.x 改到 3.0，工具組也換過一次，做法可能再變動。
- 音效與配樂不在 MIT 授權範圍內，公開影片前要逐一確認授權與標示要求。
- 使用第 2 版工具組時另受 Remotion 授權限制，4 人以上的公司要付費。
- 成品好壞仍取決於需求描述、agent 能力與人工審片。

**替代方案**

- **[Remotion](https://github.com/remotion-dev/remotion)**：用 React 寫影片的框架，附官方 Agent Skills，適合依資料大量產生影片；一定規模以上的公司要付費。
- **[Manim 社群版](https://github.com/ManimCommunity/manim)**：Python 動畫框架，適合數學與概念解說，不附剪輯與配樂指引。
- **After Effects**：設計師常用的商業軟體，適合手動精修（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - 單獨安裝 Studio：`npx skills add Leonxlnx/cinetic --skill cinetic-studio`，或把 `skills/cinetic-studio` 複製到 agent 的 skills 目錄。
  - Claude Code 與 Codex 可安裝 plugin，內含 Studio 與第 2 版的 Remotion 工具組。README 要求只選一種安裝方式。
  - Studio 的工具需要 Python 3.10 以上與含 libx264 的 FFmpeg，完整功能另需 NumPy、SciPy、skia-python、uharfbuzz 與 OpenCV。
  - 第 2 版工具組需要 Node.js 22 以上與 FFmpeg 6 以上。
- **文檔品質**：README、操作指南、範例與更新紀錄齊全；參考文件很長，主要寫給 agent 閱讀。只有英文。
- **社群活躍度**：
  - 2026 年 9 月底建立，三個月累積約 1 萬 stars。
  - 提交幾乎都來自作者，另外兩位貢獻者合計 4 次。
  - 外部使用者會回報問題並送 PR，但多個修正還在等待合併。
- **授權條款**：MIT；音效、配樂與範例影片的第三方素材各有授權。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 從腳本到成品檢查都涵蓋；中文排版與檢查有缺口 |
| 易用性 | 3 | 一段需求就能開始；相依套件多，成品要人工審片 |
| 文檔品質 | 4 | 指南與範例齊全，評測誠實；篇幅長且只有英文 |
| 社群活躍度 | 3 | 關注度高、有外部回報；開發集中在作者一人 |
| 長期前景 | 3 | 定位清楚；第 3 版剛發布，做法改動頻繁 |

- **推薦程度**：參考。需要用 agent 製作產品短片時值得一試，導演指引本身也有參考價值；第 3 版剛發布，中文影片要先避開已知問題。
- **適合對象**：想用 coding agent 製作英文產品短片，並願意親自審片的開發者與小團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/Leonxlnx/cinetic)
- [README](https://github.com/Leonxlnx/cinetic#readme)
- [cinetic-studio SKILL.md](https://github.com/Leonxlnx/cinetic/blob/main/skills/cinetic-studio/SKILL.md)
- [Studio 操作指南](https://github.com/Leonxlnx/cinetic/blob/main/docs/studio.md)
- [評測紀錄](https://github.com/Leonxlnx/cinetic/blob/main/docs/evaluation.md)
- [第 2 版安裝與 Remotion 授權說明](https://github.com/Leonxlnx/cinetic/blob/main/docs/setup.md)
- [v3.0.0 release](https://github.com/Leonxlnx/cinetic/releases/tag/v3.0.0)
- [中文分組問題（issue 25）](https://github.com/Leonxlnx/cinetic/issues/25)
- [中文閱讀速度檢查（issue 65）](https://github.com/Leonxlnx/cinetic/issues/65)
- [Windows 非 ASCII 檔名（PR 56）](https://github.com/Leonxlnx/cinetic/pull/56)
