# Working conventions (for resuming after context loss)

Pipeline: transcripts staged at /mnt/user-data/uploads/System-Design-Transcripts (pNN.srt, index.tsv)
-> compact text with [m:ss] stamps every ~50s at /home/claude/sd/compact/pNN.txt (tools/compact.py)
-> I write /home/claude/sd/src/NN.md -> `python3 tools/build.py NN` renders out/System-Design-Notes/{youtube|premium}/NN-slug.html,
   rebuilds index.html + progress.json (status done when src exists).
Pilots done & approved style: 03 (concept), 06 (design). Mirror their structure/depth.

## Source markdown syntax
- front matter: `summary: ...` then `---`
- timestamps `[@12:34]` (validated <= duration); cross-links `[[08]]` or `[[08|text]]`
- admonitions: `!!! video|add|fix|interview|warn|summary|tip "標題"` + 4-space indented body
  (video=影片重點, add=補充, fix=更正, interview=面試要點/職級, warn=誤區, summary=速查)
- diagrams: ```arch (rows split by ---, nodes by |, `id: Label / sub {kind}`, edges after `>>`: -> <-> ..> --)
  kinds: client svc db cache queue blob lb gw worker ext note. Avoid same-row non-adjacent edges w/ labels if possible.
  ```seq (participants: A=Name, ...; `A -> B : msg`, `B --> A : resp`, `note A : text`)
- Keep diagram node labels short (W grows with content; >~440px wide needs scroll on phone).

## Section template
Concept: 這集要解決的問題 / 原理 / 取捨與失效條件 / 面試中何時提、講到多深 / 常見誤區 / 可遷移的設計思維 (+當需求改變時 table) / 相關集數 / 面試前速查
Design: 定位 / 1.需求(功能+非功能+估算態度) / 2.核心實體 / 3.API / 4.高階設計 (arch) / 5.Deep Dives (每個: 瓶頸→方案比較表→選擇依據→代價; fix/add boxes) / 職級期望 / 最終架構 / 可遷移思維 + 當需求改變時 / 相關集數 / 面試前速查
Rules: 繁中+英文術語; 區分影片內容 vs 補充(add) vs 更正(fix); 不臆測影片未說; 容量估算保留推導; 重要段落附時間點.
- In arch node labels, a plain ' / ' splits label/sublabel: use full-width ／ or ・ inside text. Multi-row edges auto-route around rows.
- Done so far: 01-07 (check progress.json).

- arch：任何 '/' 都會被當成 label/sub 分隔（包括 Pub/Sub）→ 用全形 ／。
- arch：同一對節點同方向不可有兩條邊（標籤會重疊）→ 合併成一條，標籤用「；」或「／」。
