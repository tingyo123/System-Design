# System Design in a Hurry：筆記知識庫

這份筆記整理自 Bilibili 合集〈System Design in a Hurry〉（https://www.bilibili.com/video/BV1C6kRzQEdq/），共 40 集（Hello Interview）。內容依照影片的 Whisper 逐字稿整理，不是逐字翻譯。影片的說法和筆記作者的補充、更正，在頁面上用不同顏色的框分開標示。

## 閱讀

- 從 `index.html` 進入：閱讀順序、模式與集數對照、40 集卡片。
- 每一集都是一個獨立的 HTML 檔，CSS 與 SVG 圖都內嵌在檔案中，**沒有 JavaScript**，也不需要任何外部資源。
- 時間戳連結（`▶ m:ss`）會開啟 Bilibili 的原影片。
- **深色模式**：預設跟隨系統設定；右上角的 ◐ 按鈕可以切換。這個按鈕使用 CSS 的 `:has()`，需要 Chrome 105、Safari 15.4、Firefox 121 或更新的版本。

## 網站內容

| 路徑 | 內容 |
|---|---|
| `index.html` | 索引頁 |
| `youtube/01-…html` ～ `youtube/26-…html` | YouTube 系列 EP01–26 |
| `premium/27-…html` ～ `premium/40-…html` | Premium 系列 EP27–40 |
| `progress.json` | 每一集的狀態與統計 |
| `verify-result.json` | 這次部署時驗證腳本的完整輸出 |
| `VERIFICATION.md` | 驗證報告：完成狀況、缺口、已知限制 |

網站由 GitHub Actions 從 repo 中的 Markdown 原稿自動建置；建置與修改方式見 repo 的 README。

## 使用提醒

- 這是個人學習用的整理筆記，內容版權屬於原影片作者。
- 「補充延伸」與「更正／勘誤」是筆記作者依照一般技術知識所寫，**沒有逐條上網查證**。標註「未查證」的地方請特別留意。詳見 `VERIFICATION.md`。
