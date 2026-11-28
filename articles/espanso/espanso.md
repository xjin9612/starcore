---
title: Espanso
summary: 以 Rust 開發的跨平台文字展開工具，用 YAML 設定縮寫，全程在本機執行
discovered: 2026-06-28
repo: espanso/espanso
homepage: https://espanso.org
tags: [rust, cli-tools, desktop, automation, stable]
rating: 推薦
source: 其他
---
# Espanso

## 📌 項目簡介

Espanso 是跨平台的文字展開工具（text expander）：輸入事先定義的縮寫，它自動替換成完整內容。它在 Windows、macOS、Linux 的幾乎所有程式裡都能用，解決重複輸入固定文字的問題。強調隱私：全部在本機執行，不追蹤使用者。由 Federico Terzi 建立，目前由一個小型維護團隊接手。

## ✨ 主要功能

- **核心特色**：
  - 文字展開：例如輸入 `:sig` 展開成簽名檔，一個替換可以對應多個觸發字。
  - 動態內容：插入日期、剪貼簿內容、shell 指令或自訂腳本的輸出。
  - 表單（Forms）：展開時彈出表單，填入變數後再輸出。
  - 正規表示式觸發、依應用程式套用不同設定、圖片與 emoji 展開。
  - 內建搜尋列，忘記縮寫時可以搜尋後插入。
- **技術亮點**：以 Rust 開發，常駐背景偵測鍵盤輸入。設定全部是 YAML 檔，可以放進 git 管理。內建套件管理器，從 Espanso Hub 安裝社群分享的設定包。
- **使用方式**：安裝後編輯設定目錄裡的 YAML 檔，存檔即生效；用 `espanso` 指令管理服務與套件。

## 🎯 使用場景

- **適用情況**：
  - 常輸入固定格式的內容：Email 範本、客服回覆、地址、簽名檔。
  - 想要全系統通用的程式碼片段，不綁定特定編輯器。
  - 想在多台電腦用同一份縮寫設定。
- **目標用戶**：開發者、客服人員、文字工作者，以及願意編輯設定檔的進階使用者。
- **實際應用**：把常用的 git 指令、SQL 片段、回信範本設成縮寫；用 shell 指令展開今天的日期或目前的 IP。

## ⚖️ 優劣分析

**優點**

- 免費開源，三大平台都支援，設定檔格式相同。
- 設定是純文字檔，方便版本控制，也能跨機器同步。
- 功能深：變數、表單、腳本、正規表示式觸發，能處理複雜情境。
- 隱私友善，不需要帳號，資料不離開本機。

**限制**

- 沒有圖形化設定介面，要直接編輯 YAML，對非技術使用者有門檻；官網表示未來規劃 GUI。
- Linux 的 Wayland 支援仍是實驗性：要另外設定 capabilities，非美式鍵盤要手動指定配置。
- Windows 安裝檔的數位簽章較新，SmartScreen 可能跳出警告。
- 依賴模擬鍵盤輸入；搭配中文輸入法時能否正常展開，未實測。

**替代方案**

- **TextExpander**：商業軟體，有圖形介面與團隊共享，需訂閱（未實測）。
- **AutoHotkey**：Windows 限定，除了文字展開還能寫完整的自動化腳本（未實測）。
- **aText**：macOS 與 Windows 的付費文字展開工具（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - Windows：`winget install --id=Espanso.Espanso -e`、`choco install espanso`、Scoop（main bucket），或 GitHub Release 的安裝檔與免安裝版。
  - macOS：`brew install espanso`，或下載 universal 版的 dmg。
  - Linux：X11 與 Wayland 有不同的 deb 套件；也有 AppImage（限 X11）、Fedora 的 Terra RPM，或從原始碼編譯。
- **文檔品質**：官網文件完整，涵蓋安裝、比對規則、變數、表單與同步，各平台的差異寫得清楚。
- **社群活躍度**：
  - 數十名貢獻者；2025 到 2026 年持續發版，最新為 v2.4.1。
  - 有 Discord、Reddit 社群與 GitHub Discussions。
  - Espanso Hub 提供社群分享的設定包。
- **授權條款**：GPL-3.0。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 變數、表單、腳本、正規表示式觸發一應俱全 |
| 易用性 | 3 | 要寫 YAML，沒有圖形設定介面 |
| 文檔品質 | 4 | 官方文件完整，平台差異清楚 |
| 社群活躍度 | 4 | 團隊接手後持續發版，社群管道多 |
| 長期前景 | 4 | 維護團隊穩定；Wayland 支援仍在發展 |

- **推薦指數**：推薦。開源文字展開工具裡功能最完整的選擇之一，願意寫設定檔就能得到很大彈性。需要圖形介面或團隊共享時，商業工具較合適。
- **適合對象**：常重複輸入固定內容、習慣用設定檔管理工具的開發者與進階使用者。

## 🔗 參考來源

- [GitHub repo](https://github.com/espanso/espanso)
- [README](https://github.com/espanso/espanso#readme)
- [官方網站](https://espanso.org)
- [官方文件](https://espanso.org/docs/)
- [Windows 安裝說明](https://espanso.org/docs/install/win/)
- [macOS 安裝說明](https://espanso.org/docs/install/mac/)
- [Linux 安裝說明](https://espanso.org/docs/install/linux/)
- [同步設定說明](https://espanso.org/docs/sync/)
- [Espanso Hub](https://hub.espanso.org/)
- [v2.4.1 release notes](https://github.com/espanso/espanso/releases/tag/v2.4.1)
