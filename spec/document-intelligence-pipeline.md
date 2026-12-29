# uRoot 历史原始文献数字化、OCR/HTR 与证据提取规格（0.1.0）

## 1. 流水线

```
原始文件 → SHA-256 → 文档类型识别 → 页面拆分 → 图像区域识别 → OCR/HTR
→ 阅读顺序恢复 → 人名/地名/日期抽取 → 人工校对 → 证据片段 → 研究命题
```

覆盖族谱/宗谱、地方志、户籍与民事登记、移民名单、船舶名单、侨批家书、墓碑墓志、契约土地文书、历史报纸、学校社团名册、历史地图、族谱序跋与修谱记录。

## 2. 中文文献专项

支持繁体/简体、异体字、古籍避讳字、竖排（右起）、多栏版式、破损纸张、木刻字、手写字、印章、族谱世系表、传统纪年、干支与农历。`chinese_specialty_checks()` 只做检索与人工复核提示；**原文必须完整保留，不得用现代姓名或现代地名覆盖原件内容**。

## 3. 页码级溯源

每个 `EvidenceFragment`（`scripts/uRoot/data_hub/catalog.py`）必须包含 16 个字段：`source_id`、`document_id`、`artifact_sha256`、`page_id`、`folio`、`page_number`、`bbox`、`original_text`、`transcription_text`、`correction_history`、`ocr_model`、`ocr_version`、`confidence`、`reviewer`、`review_status`、`rights_status`。

点击研究结论必须能返回具体原件页和区域；`build_candidate_claim()` 把候选命题绑定到具体 `fragment_id`，状态固定 `unresolved` / `speculative`，`auto_confirmed: False`。

## 4. AI 证据提取边界

可抽取人物姓名、字号、父母子女称谓、配偶、祖籍、村落、生卒日期、科举官职、迁徙事件、港口船舶目的地、宗族支派关系。**AI 只能生成候选结构与引用，不允许自动认定真实关系**；`extract_candidate_entities()` 恒返回 `relationships_confirmed: 0`。

## 5. 模型与评测诚实边界

`scripts/uRoot/ocr.py` 现有后端仅 `mock`（JSON 夹具）与可选 `tesseract`；PaddleOCR、PaddleHTR、TrOCR 等真实模型标注 **Planned**，未接入不得写作已支持。`ocr_evaluation_metrics()` 返回 `status: planned` 与四项指标定义（字符错误率、专名召回、页码定位、人工修订率），不填写自造分数；评测集须使用公开授权文献与人工校对样本，不使用模型自生成文本评测。

## 6. 与既有模块的分工

- `scripts/uRoot/ocr.py`：底层 OCR 后端（`mock` JSON 夹具、可选 `tesseract`）、低置信度标记与转录草稿；仍为唯一实际执行文字识别的模块。
- `scripts/uRoot/research/docintel.py`：中文姓名简繁/异体归一、SHA-256 工件校验、九层记录、竖排阅读顺序、证据裁切与档案请求草稿等工具函数。
- `scripts/uRoot/data_hub/document_pipeline.py`：0.0.8 新增的确定性编排与统一 `EvidenceFragment` 16 字段出口；调用 `catalog.evidence_fragment()` 与 `provenance_chain()`，把既有能力接到七层溯源链上，不替代也不削弱既有模块。

## 7. 隐私与版权

原始资料默认保留在用户授权范围内；不允许把受限馆藏图片、现代个人户籍与受版权保护全文擅自公开发布；所有原件必须有许可与来源记录。原始基因型与在世者资料永不入库。
