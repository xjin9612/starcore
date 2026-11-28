---
title: OmniTools
summary: 自架的多功能網頁工具箱，圖片、影片、PDF、文字與資料工具上百種，檔案都在瀏覽器裡處理
discovered: 2026-09-28
repo: iib0011/omni-tools
homepage: https://omnitools.app
tags: [typescript, react, dev-tools, self-hosted, stable]
rating: 推薦
source: 其他
---
# OmniTools

## 📌 項目簡介

OmniTools 是自架的網頁工具箱，把日常會用到的小工具集中在一個網站裡：圖片與影片處理、PDF 操作、文字與清單處理、JSON／CSV／XML 轉換、日期與數學計算。README 說明所有檔案都在瀏覽器端處理，不會上傳到伺服器，因此可以放心處理私人檔案。部署只要一個 Docker container，官方網站本身就是可直接使用的公開實例。

## ✨ 主要功能

- **核心特色**：
  - 圖片：縮放、裁切、旋轉、壓縮、格式轉換（JPG、WebP 等）、去背、浮水印、分割、OCR（圖片轉文字）、QR code。
  - 影片與音訊：剪輯、裁切、壓縮、合併、變速、旋轉、轉 GIF、加入音軌、音訊格式轉換。
  - PDF：合併、分割、壓縮、旋轉、加密保護、填寫表單、擷取圖片、轉 PNG 或 EPUB、轉成 PDF。
  - 文字：Base64、URL 編解碼、大小寫轉換、文字比對、去除重複行、統計、密碼與 slug 產生器、bcrypt 等。
  - 資料：JSON 格式化、壓縮、驗證、排序、比對，JSON 轉 CSV 或 XML，以及 CSV、XML 工具。
  - 時間與數學：日期間隔、Unix 時間轉換、crontab 解讀、位元組單位換算、數字轉英文、歐姆定律等電學計算。
- **技術亮點**：
  - React 與 TypeScript 寫成，介面用 Material UI，以 Vite 建置。
  - 影片處理用 ffmpeg.wasm，PDF 處理用 pdf-lib，都在瀏覽器內執行。
  - 每個工具是獨立的模組，有腳本產生新工具的樣板，方便貢獻者擴充。
- **使用方式**：打開網站，選工具、拖入檔案或貼上文字，結果直接在瀏覽器下載。

## 🎯 使用場景

- **適用情況**：
  - 常用各種線上轉檔、壓縮網站，但不想把檔案上傳到來路不明的服務。
  - 公司或家中內網想提供一個大家都能用的工具網站。
  - 開發時需要 JSON、Base64、URL 編碼這類小工具。
- **目標用戶**：開發者、設計師、處理 PDF 與文件的辦公人員、重視隱私的使用者。
- **實際應用**：在 NAS 上跑一個 OmniTools container，家人用它合併 PDF、壓縮照片，開發者用它格式化 JSON。

## ⚖️ 優劣分析

**優點**

- 檔案在瀏覽器端處理，不會離開自己的裝置。
- 工具種類多，涵蓋多媒體、文件與開發用途，v0.7.0 一次新增 25 個工具。
- 部署簡單：一個 container、不需要資料庫或設定檔。
- MIT 授權，可自由修改與再散布。

**限制**

- 處理能力受瀏覽器限制：影片與大型 PDF 都在本機的瀏覽器裡運算，速度與可處理的大小取決於使用者的電腦（依架構推論）。
- 部分工具只有基本選項，進階需求仍要靠專業軟體。
- 版本仍在 0.x，開發主要集中在少數維護者身上。
- 翻譯還不完整：中文介面約七成。

**替代方案**

- **IT-Tools**：同樣自架，專注開發者工具，沒有圖片、影片與 PDF 處理（未實測）。
- **Stirling-PDF**：專注 PDF，功能更深，處理在伺服器端（未實測）。
- **CyberChef**：資料編碼、加解密與轉換的進階工具（未實測）。
- **DevToys**：桌面版的開發者工具箱，不需要架站（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - Docker：`docker run -d --name omni-tools --restart unless-stopped -p 8080:80 iib0011/omni-tools:latest`，再打開 `http://localhost:8080`。
  - 也可以用 README 提供的 Docker Compose 設定。
  - Docker Hub 上的 latest 映像壓縮後約 40MB，支援 amd64 與 arm64；README 寫的 28MB 是舊數字。
- **文檔品質**：README 涵蓋自架與開發流程，有新增工具的腳本說明；沒有獨立的使用文件，但工具介面本身就很直覺。
- **社群活躍度**：
  - 數十名貢獻者，2026 年的提交大多來自少數核心維護者。
  - 發版間隔不固定：v0.6.0 到 v0.7.0 隔了一年。
  - 有 Discord 社群，翻譯透過 Locize 進行。
- **授權條款**：MIT。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 工具種類多；個別工具的選項偏基本 |
| 易用性 | 5 | 一個 container 就能用，介面直覺 |
| 文檔品質 | 3 | README 足夠部署，沒有獨立的使用文件 |
| 社群活躍度 | 3 | 持續開發，但集中在少數維護者，發版間隔不固定 |
| 長期前景 | 3 | 工具持續增加；仍在 0.x，維護人力集中 |

- **推薦指數**：推薦。部署成本極低、檔案不離開瀏覽器，適合多數「偶爾需要轉檔或格式化」的情境；重度的 PDF 或影片處理仍要用專門工具。
- **適合對象**：想在家中或公司內網提供一站式小工具的人，以及不想把檔案上傳到線上轉檔網站的使用者。

## 🔗 參考來源

- [GitHub repo](https://github.com/iib0011/omni-tools)
- [README](https://github.com/iib0011/omni-tools#readme)
- [官方網站（公開實例）](https://omnitools.app)
- [v0.7.0 release notes](https://github.com/iib0011/omni-tools/releases/tag/v0.7.0)
- [工具原始碼目錄](https://github.com/iib0011/omni-tools/tree/main/src/pages/tools)
- [Docker Hub](https://hub.docker.com/r/iib0011/omni-tools)
