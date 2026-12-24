# 工作流：族谱扫描件分析（Jiapu Scan Analysis）

> 适用：手上有族谱/家谱的扫描件、影印本、缩微胶卷翻拍或手机照片，想 OCR、逐页转录、抽取世系候选并建立人物/家庭。  
> 相关：[提示词 02](../prompts/02-jiapu-scan-analysis.md)、[提示词 15](../prompts/15-ocr-review.md)、[提示词 03](../prompts/03-jiapu-lineage-reading.md)、[复核卡 02](../review-cards/02-jiapu-scan-analysis.md)、[用户模板：族谱扫描件分析](../prompts/user-templates/jiapu-scan-analysis.md)、[OCR 指南](../reference/chinese-ocr-guide.md)、[扫描与 OCR 清单](../checklists/scan-and-ocr.md)

## 输入

- 扫描件/图片（标明来源、卷册页、是否缺页、是否彩图/缩微/复印）。
- 来源信息：谱名、版本/年代、堂号、修谱者、馆藏或持有者、获取/授权说明。
- OCR 输出（可选）：`ocr_pipeline` 生成的 raw/marked/草稿。

## 步骤

1. **登记原件**：先建 `source`（`source_type: jiapu_scan`、`reliability`、引用）与 `document`（`document_type: jiapu_volume`、`repository`、`call_number`（如有）、`file` 相对路径、`pages`），原件放 `attachments/originals/`，不覆盖。
2. **扫描与整理**：保证页面顺序、卷次/页码可读；文件名仅用 ID/卷/页；缺卷首/缺页在 `capture_note`/`coverage.note` 写明。
3. **运行 OCR（先复核）**：
   ```bash
   scripts/ocr_pipeline --input /path/to/pages.json \
     --output /tmp/jiapu-ocr --backend mock \
     --document-id DOC0001 --start-id TRN0001 --synthetic --threshold 0.8
   ```
   真实图像用 `--backend tesseract --tesseract-lang "chi_tra+chi_sim"`（按本机已装语言包调整）。记录 `manifest.json` 里的 `backend.version` 与阈值。
4. **逐页人工复核**：对照原图检查 OCR 草稿；不确定字保留 `[?]`；区分正文/双行夹注/批注/朱印；将复核后内容存为自己的 `transcription`（`status: transcribed` 或 `reviewed`，填 `reviewed_by` 与日期）。不把 OCR 草稿直接改状态。
5. **逐页分析（AI 草稿可选）**：把**去标识化后的**原文片段、版式说明（竖排/横排、夹注位置）与提示词 [02](../prompts/02-jiapu-scan-analysis.md)（扫描/OCR 分析）或 [用户模板](../prompts/user-templates/jiapu-scan-analysis.md) 给 AI；输出：页面结构、人物候选、关系候选（含非亲生/出继线索）、不确定字与待查项。按 [复核卡 02](../review-cards/02-jiapu-scan-analysis.md) 检查。
6. **世系释读**：使用 [提示词 03](../prompts/03-jiapu-lineage-reading.md) 形成世系候选；注意房支、世次、排行、出继/入继、女性“某氏”、早夭、失考。每个候选标 `lead`/`speculative`，不得把“写在谱上”自动当生物学亲生。
7. **写入主库**：逐条对照原图/复核后转录，建 `person`、`family`（子女必须写 `relation_type`；非 `biological` 写 `note` 引原文）、`jiapu`（版次、卷页、馆藏、`coverage`）、`event`/`migration`（有日期地点时）。`clan`/`surname`/`zibei` 另建并附来源。
8. **更新假设与缺口**：同一人跨谱/跨来源对应、年份冲突、缺卷等写 `hypothesis`/`Open_Questions.md`。
9. **校验**：
   ```bash
   scripts/validate-vault /path/to/my-vault
   scripts/validate-vault fixtures/demo-vault   # 仅参考示例
   ```

## 人工复核检查点

- [ ] 原始文件与 OCR 输出/衍生物分开；OCR 草稿保持 `lead`/`speculative`/`ocr_generated: true`？
- [ ] 人物名、父子关系、排行、出继/入继、生卒日期逐字对照原图？
- [ ] `jisi`/`adopted`/`unknown` 等非亲生关系有原文 `note`，没有默认写成 `biological`？
- [ ] 双行夹注、批注、朱印有没有被当作正文或漏掉？
- [ ] AI 列出的“世系”里没有编造的人物、年份、地名或关系？
- [ ] 缺卷/缺页/模糊处保留为 `[?]` 或“未详”，没有脑补？

## 输出

- 至少 1 个 `document`、复核后的 `transcription`（含 `[?]` 与复核记录）、`jiapu` 记录。
- 已核对的 `person`/`family`/`event`（`household` 或 `jiapu` 来源）；未确定的候选写 `hypothesis` 或 `lead`。
- OCR 复核记录、AI 草稿更正记录、下一步缺口清单。

## 禁止事项

- 不用 AI/OCR 直接生成“完整家族树”并写入主库。
- 不把 OCR 文本当原文引用；引用以原图/原件为准。
- 不覆盖或“修复”原件；不把增强图冒充原件。
- 不在没有授权时公开受限扫描件；含在世者/敏感关系的内容保持 `private`。
- 不把字辈诗、堂号、郡望凭网络补全并写成已核实。
