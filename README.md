# System Design in a Hurry：筆記知識庫

整理自 Bilibili 合集〈System Design in a Hurry〉（https://www.bilibili.com/video/BV1C6kRzQEdq/），共 40 集（Hello Interview）。每集一頁 HTML，繁體中文、保留重要英文術語；影片的說法與筆記作者的補充、更正，在頁面上用不同顏色的框分開標示。

**線上閱讀**：https://tingyo123.github.io/system-design/

## 這個 repo 怎麼運作

推送到 `main` 時，GitHub Actions（`.github/workflows/deploy.yml`）會：

1. 安裝 `markdown`，用 `tools/build.py` 從 `src/` 重新產生 40 集頁面與索引頁；
2. 把 `site/` 裡的報告（README、VERIFICATION）一起放進網站；
3. 執行 `tools/verify.py`：檢查相對連結與錨點、時間戳範圍、必要章節、頁首欄位、沒有 JavaScript 與外部資源，**有任何錯誤就中止部署**；
4. 部署到 GitHub Pages。

Pull request 只會建置與驗證，不會部署。

## 資料夾

| 路徑 | 內容 |
|---|---|
| `src/NN.md` | 每一集的 Markdown 原稿（含自訂語法，說明見 `CONVENTIONS.md`）；`src/index.md` 是索引頁的前言 |
| `data/index.tsv` | 集數、標題、影片秒數 |
| `tools/` | `build.py`（建置）、`verify.py`（驗證）、`diagrams.py`（SVG 繪圖）、`style.py`、`meta.py` |
| `site/` | 會原樣放進網站的檔案（閱讀說明、驗證報告） |
| `.github/workflows/deploy.yml` | 建置、驗證、部署的流程 |

## 在本機建置

```bash
pip install -r requirements.txt
SD_OUT=_site python tools/build.py        # 不帶參數＝全部；也可以只建某幾集：build.py 27 28
cp site/*.md _site/
python tools/verify.py _site              # 回傳碼 0 代表通過
```

修改某一集：編輯 `src/NN.md` 後推送即可。時間戳寫成 `[@m:ss]`，跨集連結寫成 `[[NN]]`，架構圖與時序圖用 ```` ```arch ```` 與 ```` ```seq ```` 區塊。

## 沒有放進這個 repo 的東西

- **逐字稿**（`compact/pNN.txt`）沒有上傳：這是公開 repo，而逐字稿幾乎是影片的完整內容（含 Premium 集數）。`verify.py` 有一項「時間戳必須是逐字稿段落起點」的檢查，只在本機有 `compact/` 資料夾時才會執行，CI 中會略過。
- 截圖用的工具（需要 headless Chrome）。

## 使用提醒

這是個人學習用的整理筆記，是改寫與摘要，不是逐字翻譯；影片內容的版權屬於原作者。「補充延伸」與「更正／勘誤」依照一般技術知識所寫，沒有逐條上網查證，詳見網站上的 `VERIFICATION.md`。
