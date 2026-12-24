# 华人寻根研究库模板（Vault Template）

这是 `huaren-roots` 的 Obsidian 原生研究库模板。**Markdown + YAML 是唯一母版**，数据库、GEDCOM、网页和 AI 回答都只是派生视图。

## 五分钟开始

1. 把整个 `vault-template/` 复制到你自己的私有目录，例如 `~/Documents/my-roots`（不要直接在模板目录里写真实家族资料）。
2. 用 Obsidian 打开副本（或直接使用任意文本编辑器 / VS Code / Logseq 等支持 Markdown 的工具）。
3. 阅读 `START_HERE.md`；先写 `Research_Strategy.md` 与 `Privacy_and_Sharing.md`，再添加第一位祖先。
4. 在 `_meta/huaren-vault.yml` 填入你的 `vault_id` 与标题，把 `fictional` 保持为 `false`（只有测试用虚构库才设为 `true`）。
5. 从 `_templates/` 复制模板，按 ID 规则命名文件，保存到对应文件夹。
6. 运行 `scripts/validate-vault <你的库目录>` 检查结构、引用、日期、隐私规则。

## 目录结构

| 文件夹 | 实体类型 | ID 示例 | 说明 |
|---|---|---|---|
| `people/` | person | `P000001` | 人物 |
| `families/` | family | `FAM000001` | 家庭、婚姻、子女关系 |
| `clans/` | clan | `CLAN0001` | 宗族/支派 |
| `surnames/` | surname | `SUR0001` | 姓氏、堂号、郡望、字辈 |
| `jiapu/` | jiapu | `JIAPU0001` | 族谱版本与馆藏 |
| `places/` | place | `PLACE0001` | 历史地名 |
| `sources/` | source | `SRC0001` | 史料来源与引用 |
| `documents/` | document | `DOC0001` | 扫描件、文献、附件登记 |
| `transcriptions/` | transcription | `TRN0001` | 逐页转录与 OCR 草稿 |
| `migrations/` | migration | `MIG0001` | 迁徙路线与事件 |
| `events/` | event | `EVT0001` | 生平事件 |
| `archive-requests/` | archive_request | `REQ0001` | 查档请求与回复 |
| `interviews/` | interview | `INT0001` | 口述访谈与同意 |
| `hypotheses/` | hypothesis | `HYP0001` | 可证伪假设与反证 |

## 三条硬规则

- **原始值优先**：日期、地名、姓名原文与规范/换算结果分字段保存；校验器从不替你补全缺失日期。
- **关系不默认亲生**：家庭记录里每种子女关系都写 `relation_type` 与依据。嗣子（`jisi`）、承祧（`lineage_designated`）、收养、继子女、寄养必须写明说明，绝不能被错误导出为亲生。
- **活人不公开**：`living_status` 为 `living` 或 `unknown` 的人物默认不进入可分享 GEDCOM；`privacy.level: public` 只能用于已故且非敏感记录。

## 附件与文件命名

- 实体文件名必须以稳定 ID 开头，例如 `people/P000001-陈永福.md`。
- 扫描原件放 `attachments/originals/`，派生增强图放 `attachments/derived/`，涉及隐私的限制文件放 `attachments/restricted/`。
- 文档记录的 `file` 必须是库内相对路径，不能指向库外绝对路径或使用 `..`。
- ID 一经分配不再复用；人物合并要留下假设/否决记录，不能删除原记录冒名顶替。

## 与工具的关系

`validate-vault` 检查结构、枚举、引用完整性、家庭互反关系、附件路径与隐私规则；`gedcom_export` 从库导出 GEDCOM 7.0.18 或 5.5.1；`scripts/ocr_pipeline` 生成人工复核前的 OCR 草稿。它们都不会修改你的原始记录。详细规范见仓库的 `spec/` 与 `reference/`。
