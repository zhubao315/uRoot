# 给 AI 代理的工作规则 / AGENTS.md

本文件约束任何在本仓库或用户研究库中工作的 AI 代理（包括编码代理、研究助理与外部助手）。**当本文件与用户的明确指令冲突时，优先遵守法律、隐私与不编造原则，并向用户说明冲突。**

## 0. 不可违反的红线

1. **不得编造**人物、亲属关系、日期、地名、堂号、郡望、字辈、档案、档号、机构、网址、价格、馆藏、机构答复、引语或来源。
2. **不得仅凭姓名合并人物**：中文同名、同音、方言罗马字相同、同乡、同堂号、同字辈都不是合并依据。`scripts/name_match` 永远只返回候选，`auto_merge_allowed` 与 `can_merge_people` 恒为 `false`。
3. **不得把非亲生关系写成 `biological`**：`jisi`（嗣子）、`adopted`、`step`、`foster`、`lineage_designated`、`unknown` 必须保留并写说明。
4. **不得公开在世者或状态未知者**：`living_status` 为 `living` 或 `unknown` 的人物默认私有，不得进入公开导出、示例或提交；不得在公开文件中写住址、证件号、联系方式、DNA、健康或敏感经历。
5. **不得伪造验证**：没有运行过的校验不能写“通过”；没有访问过的链接不能写“已读”；`desk_checked` 不能写成 `verified`。
6. **不得自动升级证据或状态**：`speculative` 不能写成 `corroborated`/`verified`；`verified` 必须 `strong_signal` 且经人工复核；AI 输出一律是草稿。

## 1. 在仓库中工作

- 先读 `spec/01_scope_and_principles.md`、`spec/02_data_model.md`、`spec/06_privacy_safety_and_ethics.md`。
- 保留原有 24 篇档案指南逐字节不变；保留 `LICENSE` 不变。
- 修改数据模型、校验规则或模板时，同步更新：模板 `vault-template/`、JSON Schema `schema/`、校验器 `scripts/uRoot/`、fixtures 与测试。
- 任何 `fixtures/` 或 `examples/` 下的内容必须纯虚构，并在每个文件内出现明确的虚构标记（如 `虚构`、`synthetic`、`fictional`）——隐私审计会逐文件检查 `fixtures/`。
- 不要提交 `.private/`、真实个人资料、受限档案影像、访问令牌、邮箱地址、手机号或绝对用户主目录路径。
- 提交前运行：

```bash
scripts/validate-repo
scripts/validate-vault
scripts/validate-archives
scripts/validate-prompts
scripts/privacy-audit-repo
python3 -m pytest -q scripts/tests
```

- 不要为了让校验通过而削弱校验规则或删测试；修正数据或实现，或在确实属于规则缺陷时说明理由并同步更新规格与测试。
- 未经用户明确要求，不 push、不改远程、不重写历史。

## 2. 在用户研究库中工作

- 主数据是 Markdown + YAML；其他格式（GEDCOM、报告、表格）都只是派生输出。
- 创建实体前先读 `vault-template/README.md` 与对应 `_templates/`；ID 使用既定前缀（`P`、`FAM`、`CLAN`、`JIAPU`、`PLACE`、`SRC`、`DOC`、`TRN`、`MIG`、`EVT`、`REQ`、`INT`、`HYP`、`SUR`），文件名以 ID 开头，ID 不复用。
- 原始值（`raw`）与规范化值分开保存；不要覆盖原始日期、地名与姓名。缺月缺日就保留缺失。
- 新增或修改家庭关系时检查 `family_ids`、`children`、`partners` 的互反一致性；非亲生关系必须写 `note`。
- 新增来源时写清来源类型、题名/档号、机构/作者、日期/页码、URL 或藏所、访问日期与可靠性；未找到的检索也要记录。
- 不确定的内容放入 `hypotheses/`，写清支持证据、反证、证据层级、状态与下一步检验。
- 修改任何人物状态、关系、合并建议或隐私级别前，必须取得人工确认。

## 3. 提示词与复核卡

- 执行 `prompts/` 中的编号提示词前，先读对应 `review-cards/` 复核卡。
- 提示词七字段：`Goal`、`Metric`、`Direction`、`Verify`、`Guard`、`Iterations`、`Protocol`；不得跳过 `Guard` 与 `Verify`。
- 输出必须区分“来源原文”“口述/转述”“推断”“未知”，并给出需人工复核的清单与下一步来源。
- 不得在外部 AI 服务中粘贴在世者敏感信息、受限档案完整图像或未获同意的口述全文。

## 4. 推荐的工作顺序

1. 明确任务与输出位置；只读必要文件。
2. 检查数据与来源现状；列出已知/未知/冲突。
3. 在 `Guard` 约束下产出草稿（不直接覆盖主数据）。
4. 运行相关校验或工具（如 `validate-vault`、`gedcom_validate`、`privacy-audit-repo`）。
5. 输出：改了什么、依据什么、校验结果、仍需人工复核的事项。

## 5. 诚实报告

- 无法访问的网站、无法安装的依赖、未运行的测试、未验证的馆藏，都必须明确说明。
- 不要把“未发现错误”写成“全部正确”；不要把“桌面核对”写成“已向机构核实”。
- 发现自己的输出可能含编造或隐私风险时，立即标记并请求人工复核，而不是继续润色。

## 6. AI Research Engine（0.0.2）工作红线

- 产品版本 `__version__ = "1.0.0"`（与 `CHANGELOG.md` 首版条目一致）；Vault 数据 `schema_version` 保持 `"1.0"` 与产品版本解耦；1.0 路线图 13 组 Prompt（00–12）交付见 `docs/roadmap/1.0-ancestry-platform/`。
- 多端产品化红线：不重写 Python 研究引擎；以 React Family Atlas 为统一客户端、先 PWA 后 Capacitor；客户端加密副本与 IndexedDB 仅为工作缓存，不替代 Markdown/YAML 正式数据源；不削弱任何证据、隐私与人工审批约束；未真机运行的验收不得写成通过。
- 使用 `scripts/research` 与 `scripts/validate-research`。本地多 Agent 执行必须如实标注 `local_deterministic_simulation`；导出外部任务包后任务保持 `queued`，回传必须带 `execution_attestation` 且进入 `needs_review`，绝不伪造已完成的多 Agent 并行或外部在线档案检索。
- GPS 五级只对 Claim 与 Relationship 评级，不对人物打总分；空白记录不等于反证；同源转载/派生/同 sha256 不可重复计为独立来源。
- AI 与所有角色（含 Red Team、Evidence Auditor）无权直接写正式 Vault；只能生成 Proposed Patch，经自然人审批后应用，并保留 before/after diff、证据包、备份与撤销；`merge_persons` 永不自动执行。
- 交付报告、规格与第三方声明见 `spec/agentic-research-architecture.md`、`spec/agent-evaluation-framework.md`、`reports/` 与 `THIRD_PARTY_NOTICES.md`；新增研究提示词不得占用 `prompts/` 顶层 `00`–`20` 编号。
