# 清单：扫描与 OCR（Scan and OCR）

> 用于族谱、碑刻、证件、侨批、户籍等纸质/缩微/照片的数字化与 OCR 草稿处理。目标：原件安全、文件可追溯、OCR 不当事实。  
> 相关：[OCR 指南](../reference/chinese-ocr-guide.md)、[工作流：族谱扫描分析](../workflows/jiapu-scan-analysis.md)、[提示词 15](../prompts/15-ocr-review.md)、[复核卡 15](../review-cards/15-ocr-review.md)、[附件规范](../reference/vault-data-model.md)

## 扫描前

- [ ] 确认是否允许拍照/扫描/复制（档案馆/图书馆/私人收藏者条款；受限影像保持私有）。
- [ ] 检查原件状态：脆化、虫蛀、粘连、折痕、订线；不拆订、不压平硬折、不用胶带/口水/湿手。
- [ ] 记录来源信息：谱名/证件名、版本/年代、卷/册/页、馆藏号/档号、持有人、拍摄日期、许可（如有）。
- [ ] 清理扫描台/手机镜头；关闪光（避免反光）；准备书镇/支撑（不伤原件）。
- [ ] 决定分辨率：文字/夹注 300–400 dpi（小字可 600）；彩色或灰度；保存 TIFF 母版或高质量 JPEG/PNG。

## 拍摄/扫描

- [ ] 正对页面、包含完整页边/天头地脚（可能有批注/页码）；相邻页/卷次可读。
- [ ] 同一页多拍确保清晰；避免手指、阴影、反光、裁切。
- [ ] 命名：`<来源ID>-<卷/册>-<页>-<序号>.<ext>`（如 `SRC0001-v03-p012-01.tif`），不含真实在世者敏感信息。
- [ ] 原件与派生图分开：原件放 `attachments/originals/`；增强/裁切放 `attachments/derived/` 并在 `capture_note` 注明。
- [ ] 记录缺页/缺卷/破损/模糊（不要用后期“修复”冒充原件）。
- [ ] 清除公开版图片的 GPS/设备元数据（保留母版私有）。

## 登记到库

- [ ] 在 `sources/` 建 `SRC####`（`source_type`、`reliability`、`citation`、`repository`、`call_number` 如有、`url` 仅真实 http(s) 或 `null`）。
- [ ] 在 `documents/` 建 `DOC####`：`document_type`、`repository`、`call_number`、`jiapu_id`（如适用）、`page_count`、`file`（库内相对路径）、`pages`（含 `transcription_ids`）、`capture_note`。
- [ ] 在 `transcriptions/` 建 `TRN####`：`document_id`、`page_ref`、`raw_text`、`uncertainty_markers`、`ocr_generated`、`reviewed_by`。
- [ ] 附件路径无 `..`、无绝对路径；文件实际存在；重建后 `scripts/validate-vault` 通过。

## OCR（先机器、后人工）

- [ ] 选择后端：
  - `mock`：用于 JSON 测试/教学（`scripts/ocr_pipeline --input fixtures/ocr/sample_pages.json --output /tmp/ocr-out --backend mock --synthetic --document-id DOC0001 --start-id TRN0001`）；
  - `tesseract`：真实图像目录（`--input /path/to/images/ --backend tesseract --tesseract-lang "chi_tra+chi_sim"`，需安装对应语言包；失败会明确报错）。
- [ ] 设置阈值（默认 0.8）；查看 `manifest.json`：后端与版本、每页 raw/marked SHA-256、低置信度 token 列表。
- [ ] 检查 OCR 草稿 frontmatter：`status: lead`、`evidence_tier: speculative`、`ocr_generated: true`、`reviewed_by: null`、`uncertainty_markers` 含 `"[?]"`（如有）。
- [ ] 草稿输出到新目录，不直接放进主库当完成转录；不覆盖人工复核稿。

## 人工复核（必须）

- [ ] 原图与草稿并排，逐行核对；优先人名、世次、生卒、房支、出继/入继、地名、日期、数字。
- [ ] 低置信度 `[?]` 处：对照原图判断；仍不确定就保留 `[?]` 并在正文写可能候选与依据（不猜补）。
- [ ] 区分竖排/横排、双行夹注、批注、朱印、缺笔/避讳、虫蛀；不让夹注混入正文。
- [ ] 世系连线/“某子”关系依版面重建为候选，不把 OCR 行顺序当亲属关系。
- [ ] 完成复核后，人工更新 `status: transcribed` 或 `reviewed`、`reviewed_by`、日期；保留原 OCR 草稿与更正记录。
- [ ] 是否把 OCR/AI 候选误写进 `person`/`family` 且标了 `verified`？如有一律回退。

## 完成标准

- [ ] 原件未损坏、未覆盖；派生图单独保存。
- [ ] 来源/文献/转录/附件登记完整，路径合法，`validate-vault` 通过。
- [ ] OCR 草稿与人工复核稿状态分明，不确定处有 `[?]` 与说明。
- [ ] 涉及在世者/敏感内容为 `private`，未公开上传。
- [ ] 后续缺口（缺卷/模糊/待查）写入 `Open_Questions.md`。
