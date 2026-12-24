# 中文族谱与档案 OCR 指南 / Chinese OCR Guide

> 适用：族谱扫描件、碑刻拓片、户籍/侨批/旧报刊的 OCR 预处理、转录与人工复核。  
> 相关：`scripts/ocr_pipeline`、`fixtures/ocr/sample_pages.json`、[扫描与 OCR 清单](../checklists/scan-and-ocr.md)、[提示词 15](../prompts/15-ocr-review.md)

## 先说结论

**OCR 只产出待复核草稿。** 中文族谱的竖排、双行夹注、异体字、缺笔、虫蛀、朱印批注、手写与木刻混排，都会让 OCR 出错；错误识别出的名字、年份与世次如果直接进主库，比“空着”更危险。本工具箱的规则是：

1. 原件/扫描件与 OCR 输出、人工转录分开保存，不覆盖原始文件。
2. OCR 草稿一律 `status: lead`、`evidence_tier: speculative`、`ocr_generated: true`、`reviewed_by: null`。
3. 低置信度（低于阈值，默认 0.80）的 token 后追加 `[?]`，原文不丢弃；不猜、不补。
4. 只有对照原图逐字核对后，才由人工把状态改为 `transcribed` / `reviewed` 并填写 `reviewed_by`。
5. 不确定的世系关系（尤其“出继/入继/某氏子”）按原文保留并标 `unknown` 或 `jisi`，不默认亲生。
6. 输出目录只放派生草稿；重复运行会覆盖该目录中的同名派生文件，因此每次建议用新的输出目录，人工复核后的转录稿应另存回库中。

## 推荐扫描规格

| 项目 | 建议 | 说明 |
|---|---|---|
| 分辨率 | 300–400 dpi（小字/夹注可到 600 dpi） | 族谱世系表字小且密；低分辨率会丢笔画 |
| 色彩 | 彩色或灰度 | 朱印、批注、纸张老化与墨色差异有帮助 |
| 格式 | TIFF（母版）或高质量 JPEG/PNG | 有损压缩会损伤细笔画；保存原始文件不覆盖 |
| 拍摄 | 正对页面、避免反光与手指 | 可加书镇；不要裁掉天头地脚（可能有批注） |
| 命名 | `来源ID_卷_页_序号`（如 `SRC0001_v03_p012_01.tif`） | 文件名不含真实在世者敏感信息；与 `DOC`/`TRN` 关联 |
| 元数据 | 在 `document` 记机构、档号、卷/册/页、拍摄日期、版权/许可 | 扫自图书馆/档案机构时先确认复制与使用条款 |

## 版面与文字难点

- **竖排右起**：传统族谱从右向左、从上到下；世系表横读顺序也常是右起。自动阅读顺序易错，需先人工判断版面。
- **双行小字**：常见于夹注（生卒、葬地、妻室、子嗣数、出继注）；OCR 可能把两行拼成一行或把夹注混入正文。
- **异体字与简繁**：不需在转录阶段“规范化”成现代简体；保留原字形，可在旁注写通行字。
- **缺笔/避讳**：清版避康熙“玄烨”、乾隆“弘历”等讳可能缺笔或改字；不要当作错字随意改。
- **手写批注与朱印**：修补、添丁、过继批注常是后来手写，与木刻正文不同；转录时标注层次（正文/批注/印记）。
- **表格与连线**：世系表用“某子”或直线连接；OCR 读不出关系，需人工依版面重建候选家庭。
- **虫蛀、水渍、裁切**：无法辨认处写 `[?]` 或 `[缺]`，在 `uncertainty_markers` 与正文记录。
- **页码与卷次**：缺卷首/缺页常见；记录“缺卷首，页码自卷三起”，不要假设缺失内容。

## 本工具箱的 OCR 流程

### 1. 登记原件

在 vault 中创建 `document`（如 `DOC0001`），登记 `repository`、`call_number`、`file`（库内相对路径）、`pages` 与拍摄/版权说明。原件文件放在 `attachments/originals/`，不在 OCR 阶段改写。

### 2. 运行 `ocr_pipeline`

```bash
scripts/ocr_pipeline --input fixtures/ocr/sample_pages.json \
  --output /tmp/huaren-ocr-out --backend mock --synthetic \
  --document-id DOC0001 --start-id TRN0001
```

- 输入（mock 后端）是页清单 JSON：顶层含 `synthetic`、`engine`、`engine_version` 与 `pages` 列表；每页含 `page`、可选 `image`，以及 `tokens`（`{text, confidence}` 列表，置信度 0–1）或整页 `text`。示例见 [fixtures/ocr/sample_pages.json](../fixtures/ocr/sample_pages.json)，其内容为纯虚构。
- `--backend mock`：按输入 token 与置信度生成可复现草稿，用于测试、教学与离线演示。
- `--backend tesseract`：把 `--input` 当作**页面图像目录**（png/jpg/jpeg/tif/tiff/bmp），调用本机 `tesseract`（`--tesseract-lang` 默认 `chi_tra+eng`，需安装对应语言数据）；缺失或失败时明确报错，不静默降级，也不生成逐 token 置信度。
- `--threshold`（默认 0.80）：低于阈值的 token 后追加 `[?]`，原文与 `confidence` 记入 `ocr_low_confidence_tokens`；`--date` 默认 `2026-12-24`（可改）；`--source-id` 可重复传入以挂接来源；`--synthetic` 标记输出为虚构示例。
- 输出目录结构：`raw/page-0001.txt`（原始 OCR 文本）、`marked/page-0001.txt`（带 `[?]`）、`transcriptions/TRN0001-page-0001.md`（草稿）、`manifest.json`（输入 SHA-256、每页 raw/marked 的 SHA-256、低置信度 token、状态）。草稿 frontmatter：`entity_type: transcription`、`status: lead`、`evidence_tier: speculative`、`ocr_generated: true`、`reviewed_by: null`、`raw_text`、`ocr_backend`、`ocr_low_confidence_tokens`，以及 `uncertainty_markers`（低置信度 token 对应的 `[?]` 标记会列出）。
- 重复运行会覆盖输出目录中的同名派生文件（不触碰输入文件）；请使用新目录，或先保存人工复核后的稿子。

### 3. 人工复核

1. 打开原图与草稿并排（Obsidian 分屏或任意图片查看器）。
2. 逐行核对，优先核对**人名、世次、生卒、房支、出继、地名、日期**。
3. 把不确定处改成 `[?]` 并在正文或复核记录写“原图模糊/缺笔/待查方志”。
4. 对照版式重建人物与家庭候选（父母、子女、排行、关系类型），写为 `lead` 或 `hypothesis`，不要直接建“已核实”人物。
5. 在草稿 frontmatter 人工更新 `status: transcribed`（已逐字转录）或 `reviewed`（已对照其他来源复核）；填写 `reviewed_by`（可用化名或角色，不填真实联系方式）与日期。OCR 草稿在复核前不得标 `reviewed` 或 `verified`。

### 4. 复核后抽取数据

- 将确定的人名/关系写入 `person`/`family`（按 [数据模型](vault-data-model.md)）；不确定的写 `hypothesis`。
- 原文异体字、字号、双行夹注、过继说明保留在 `notes`、`variants` 与家庭 `note`。
- 运行 `scripts/validate-vault`；OCR 草稿的引用与状态必须合法。

## 常见错误

| 错误 | 后果 | 正确做法 |
|---|---|---|
| 把 OCR 文本直接当原文引用 | 引用错误、误认祖先 | 引用原图页/原件，OCR 只作检索辅助 |
| 把 `[?]` 删除或猜字补上 | 丢失不确定性、制造假祖先 | 保留 `[?]`，在正文说明可能候选与依据 |
| 把双行夹注当正文人名 | 虚构人物或错置父子关系 | 先分层次再转录，必要时双栏记录 |
| 一次 OCR 后直接标 `reviewed` | 伪造人工复核 | 必须逐页对照原图，记录复核日期与复核人 |
| 用修图“修复”原件后覆盖 | 破坏证据链 | 保留原件；增强图另存并注明是派生图 |
| 上传含在世者信息的原件到公开仓库 | 隐私与版权风险 | 私有库保存，公开示例只用虚构件 |

## 质量自检清单

- [ ] 每页草稿 `ocr_generated: true`、`status: lead`、`reviewed_by: null`（复核前）？
- [ ] `[?]` 与 `uncertainty_markers` 对应？
- [ ] 人名、世次、生卒、出继、地名是否已对照原图逐字核对？
- [ ] 双行夹注、批注、朱印是否与正文区分？
- [ ] 是否把 OCR 结果错误标为 `transcribed`/`reviewed`/`verified`？
- [ ] 原图与派生增强图是否分开保存？
- [ ] 是否运行了 `scripts/validate-vault`？

## 延伸

- [工作流：族谱扫描分析](../workflows/jiapu-scan-analysis.md)
- [提示词 02：族谱扫描逐页分析](../prompts/02-jiapu-scan-analysis.md) 与 [提示词 15：OCR 审核](../prompts/15-ocr-review.md)
- [复核卡 02](../review-cards/02-jiapu-scan-analysis.md)、[复核卡 15](../review-cards/15-ocr-review.md)
- [证据与置信度](evidence-and-confidence.md)
