# 從這裡開始 / START HERE（繁體中文）

> 你不需要先成為歷史學家，也不需要先買任何軟體。先用一週時間把「已知、未知、想查、能給誰看」弄清楚，再開始加入祖先。

## 第 0 步：選一個入口

- **第一次尋根**：依本頁順序進行。
- **只想先看模板**：打開 [vault-template/Home.md](vault-template/Home.md)。
- **想先讀故事**：跳到三個純虛構案例——[大陸宗族 A](examples/case-a-mainland-clan.md)、[新加坡海外華人 B](examples/case-b-overseas-singapore.md)、[大陸—香港—台灣跨境 C](examples/case-c-cross-border.md)。
- **想直接用 AI**：先讀 [prompts/README.md](prompts/README.md)，再選一個可複製模板，例如 [祖籍地調查](prompts/user-templates/ancestral-origin-investigation.md)。
- **簡體中文**：[START_HERE.md](START_HERE.md)。

## 第 1 步：先讀三篇，不要先建樹

1. [什麼是尋根：先找證據，再連關係](guides/beginner-01-what-is-root-tracing.md)
2. [用 Obsidian 建自己的研究庫](guides/beginner-02-obsidian-setup.md)（不想用 Obsidian 就看 [無 Obsidian 方案](guides/no-obsidian-setup.md)）
3. [AI 能做什麼、不能做什麼](guides/beginner-06-ai-responsibly.md)

三條底線：**不編造**（不知道就寫未知/待查）；**不憑名字合併**（同音、方言羅馬字相同、同姓同鄉都可能是不同人）；**不公開在世者**（`living_status` 為 `living` 或 `unknown` 的人物預設私有，不進公開匯出）。

## 第 2 步：建立你的庫與邊界

```bash
cp -r vault-template ~/Documents/my-roots
```

用 Obsidian 打開 `~/Documents/my-roots`，依次填寫 `Research_Strategy.md`、`Privacy_and_Sharing.md`、`Open_Questions.md`，並在 `_meta/huaren-vault.yml` 把 `fictional` 保持為 `false`。完成 [第一週清單](checklists/first-week.md) 後再加入第一位祖先；加入每個人前先看 [加入祖先之前](checklists/before-you-add-an-ancestor.md)。

## 第 3 步：蒐集口述與家庭材料

- 先問長輩，再查檔案：[採訪長輩](guides/beginner-04-interview-elders.md) 與 [口述訪談清單](checklists/interview-elders.md)。
- 保留方言稱呼、地名原文、物件與照片；不要誘導長輩給出「正確答案」。
- 錄音、引用與分享範圍都要事先取得同意；敏感內容預設私有。
- 每份材料建 `SRC` 來源、掃描件建 `DOC`、逐頁轉錄建 `TRN`。

## 第 4 步：讀族譜與處理掃描件

- 先讀卷首、目錄、凡例、跋，再看世系表：[怎樣讀一部族譜](guides/beginner-03-read-a-jiapu.md)。
- 使用 [族譜掃描分析流程](workflows/jiapu-scan-analysis.md) 與 [掃描/OCR 清單](checklists/scan-and-ocr.md)。
- OCR 只產草稿：保留 `[?]` 標記，對照原圖人工複核；不要把草稿升級為 `reviewed`。
- 遇到「出繼/入繼/承祧/螟蛉」，使用 `jisi`、`lineage_designated`、`adopted` 等類型並寫原文說明，不要一律寫成 `biological`。

## 第 5 步：查檔案與聯繫機構

- 先看 [archives/README.md](archives/README.md)，按祖籍地（大陸/港澳台）與僑居地兩端選指南。
- 查檔前列關鍵詞、舊地名、姓名變體與年代；查檔後記錄「查到什麼」與「沒查到什麼」。
- 起草請求前讀 [查檔請求清單](checklists/archive-request.md)；寄出前在官網核實機構名稱與聯繫方式。
- 到館或遠端複製規則見 [到館與遠端查檔](guides/beginner-05-archive-visit-and-remote-request.md)。

## 第 6 步：整理、驗證、匯出

- 每條主張寫清來源、證據層級與狀態；對照 [證據與置信度](reference/evidence-and-confidence.md)。
- 日期、地名、姓名保留原文，規範值另存；工具見 [曆法換算](reference/calendar-conversion.md)、[歷史地名](reference/historical-place-mapping.md)、[姓名與羅馬字](reference/chinese-naming-and-romanization.md)。
- 定期執行 `scripts/validate-vault ~/Documents/my-roots`。
- 匯出 GEDCOM 前先做隱私審查；預設排除在世者與狀態未知者，詳見 [GEDCOM 匯出](reference/gedcom-chinese-export.md) 與 [安全分享清單](checklists/share-safely.md)。

## 第 7 步：用 AI 的正確姿勢

1. 從 [prompts/README.md](prompts/README.md) 選提示詞或 [使用者模板](prompts/user-templates/ancestral-origin-investigation.md)。
2. 只提供必要資訊；貼上前移除在世者證件號、住址、聯繫方式與受限檔案影像。
3. 把輸出當草稿，逐項對照 [複核卡](review-cards/README.md) 與原始來源。
4. 用 [核驗 AI 結論清單](checklists/verify-ai-findings.md)，通過人工複核後才寫入主庫或升級狀態。

## 三個虛構案例

| 案例 | 情景 | 可以學到 |
|---|---|---|
| [案例 A：大陸宗族](examples/case-a-mainland-clan.md) | 福建同安樟溪陳氏，族譜、墓碑、方志與 1950 年代團聚 | 世系表釋讀、非親生關係、地名與日期保留 |
| [案例 B：新加坡海外華人](examples/case-b-overseas-singapore.md) | 閩南陳氏經新加坡、馬來西亞與印尼，Tan Kim Bok 同名辨析 | 英文/方言姓名變體、兩端口徑、同名不合併 |
| [案例 C：跨境家族](examples/case-c-cross-border.md) | 大陸—香港—台灣三地親屬與遷移 | 跨境時間線、隱私分級、GEDCOM 匯出排除規則 |

所有人物、檔案號與事件均為虛構，不對應真實個人或館藏。

## 常用入口速查

- 工作流：[開始尋根](workflows/getting-started.md)、[祖籍調查](workflows/ancestral-origin-investigation.md)、[海外反向尋根](workflows/overseas-chinese-reverse-tracing.md)、[證據複核](workflows/evidence-review.md)
- 參考：[資料模型](reference/vault-data-model.md)、[隱私與在世者](reference/privacy-and-living-persons.md)、[來源引用](reference/source-citation-zh.md)、[檔案維護](reference/archive-maintenance.md)
- 規範：[產品願景](spec/00_product_vision.md)、[範圍與原則](spec/01_scope_and_principles.md)、[驗收報告](spec/acceptance-report.md)

## 最後提醒

尋根不是「把樹填滿」。它是記錄已知、承認未知、保留反證、尊重在世者，並在每一次結論旁寫下「我為什麼相信它」。慢一點，但每一步都能複核。
