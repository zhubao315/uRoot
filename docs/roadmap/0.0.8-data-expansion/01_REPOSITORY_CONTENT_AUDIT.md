# 01 · 全仓库内容审计（0.0.8 基线）

> 审计基线：`main · f563baef80e1 · 2026-12-29`（v0.0.7）。
> 审计方式：实际读取本仓库目录树、数据文件、脚本、规格、校验器与首页后逐项分类；外部资源现状依据用户提供的《uRoot 深度审计与公开资料建设方案》与本次在线抽查（CBDB API 授权页、Shared cM Project v4.0 版本线索），未在线逐馆核验的条目一律标注 `desk_checked` / `last_verified: null`。
> 本阶段**只做审计与规划**，不批量下载数据、不修改原始家谱、不改变现有 DNA 算法、不破坏 Vault Schema 1.0。

## 1. 审计结论摘要

uRoot 已经具备较完整的研究工具与档案指南体系，但**数据资源层明显落后于工具层**：`data/` 下只有 3 个检索提示表（合计 82 条条目），尚不存在 `data/registry/`、`data/catalog/`、`data/manifests/`、`data/public/`、`data/derived/`、`literature/` 等公开数据管理体系。45 篇档案指南回答的是「去哪里查」，尚未回答「具体有什么资料、能关联到谁、授权如何」。

因此 0.0.8 的核心不是再增加功能菜单，而是建设**可追踪、可审计、可更新、遵守授权**的 Open Research Data Hub，并把「工具 + 指南」升级为「工具 + 指南 + 真实公开数据目录与文献索引」。

## 2. 内容分类清单

按来源与可复用性质，将仓库现有内容分为 10 类：

| 类别 | 实际位置与规模 | 性质 | 审计评价 |
|---|---|---|---|
| ① 已有真实外部数据 | 无独立外部数据集；仅 `data/calendar/era-years.yml`（34 条）、`data/names/dialect-romanizations.yml`（25 组）、`data/places/historical-places.yml`（23 条）为人工整理的检索提示表 | 人工整理提示表，非权威库 | 可继续作为检索线索，但必须标注 `requires_verification=true`，不得冒充权威地名/姓氏/人物库 |
| ② 纯虚构 fixture | `fixtures/demo-vault/`（14 类实体、含 `synthetic`/`虚构` 标记）、`fixtures/dna/`（6 个 CSV/JSON 夹具，约 5 匹配 6 片段）、`fixtures/golden-runs/`、`fixtures/ocr/sample_pages.json`、`apps/family-atlas/src/demo.ged` | 纯虚构，隐私审计逐文件检查标记 | 合规；但规模小，不代表真实数据表现，也不得当作公开资料 |
| ③ 研究指南（档案） | `archives/` 共 45 篇（`README.md` 不计）；其中 24 篇原有国际指南逐字节保留，21 篇新增华人指南（大陆 6、港澳台 3、海外总论与 11 分国/区域） | `desk_checked`，`last_verified: null` | 覆盖广，缺少实际资料集与馆藏记录 |
| ④ 检索提示表与参考文档 | `reference/` 13 篇、`data/` 3 个 YAML | 人工整理 | 与 ③ 互补，尚无结构化登记 |
| ⑤ 外部 API 接入 | 目前仓库**无运行时外部 API 客户端**；`scripts/uRoot/dna/importers.py` 仅解析用户导出 CSV/TSV | 无在线抓取 | 保持「不默认在 CI 抓取远程数据」的原则 |
| ⑥ 仅保存 URL 的资源 | 散见于 `archives/` 与 `reference/` 各篇 | URL 线索 | 缺少统一的来源登记、核验日期与授权状态 |
| ⑦ 已具授权的数据 | 无第三方数据集入库；`LICENSE` 为 MIT，仅覆盖本仓库代码 | 代码 MIT | **数据不得自动继承 MIT**，须逐数据集记录各自许可 |
| ⑧ 尚未完成授权审核的数据 | 无 | — | 建立登记机制后，所有候选源默认 `needs_rights_review` |
| ⑨ 过时、重复或缺少来源的数据 | 无明确过时数据；但 `data/places/historical-places.yml` 中 `last_checked: "2026-12-24"`、`data_updated: "2026-12-25"`，注释明确「未在线逐条复核」 | 需核验 | 维持诚实标注，不因更新而抬高 `last_checked` |
| ⑩ 公开网站与仓库数据一致性 | `docs/index.html` 展示 0.0.7 功能与指南入口；`docs/sitemap.xml` 与 `docs/assets/` 与仓库一致 | 一致 | 首页尚无「公开研究资源中心」，需新增目录入口 |

## 3. 已有能力盘点（对照 0.0.7）

| 模块 | 当前实现 | 审计评价 |
|---|---|---|
| 家谱数据层 | 14 类 Vault 实体、GEDCOM 5.5.1 / 7.0.18 导入导出、`schema/uRoot-frontmatter.schema.json` | 基础不错；不改 Schema 1.0 |
| 全球档案指南 | 45 篇 | 覆盖广，缺实际资料集 |
| 历史姓名 | 中文简繁/异体、方言罗马字 25 组 | 有扩充空间 |
| 历史地名 | YAML 提示表 23 条 | 规模较小 |
| AI 研究引擎 | 8 角色、DAG、GPS 五级、Proposed Patch、红队 | 结构完整；本地 `local_deterministic_simulation` |
| DNA 研究 | 9 模型、9 Schema、CSV/TSV 导入、共享 cM 筛查、并查集聚类、同 build 片段重叠、三角验证候选 | 第一阶段实现；虚构夹具约 5 匹配 6 片段 |
| 历史迁徙 | Vault 迁徙实体与地点关联 | 缺真实记录 |
| 文献处理 | `scripts/uRoot/ocr.py`、`scripts/uRoot/research/docintel.py`、九层中文转录、HTR 检索、竖排排序、证据裁切、PDF 报告 | 可发展为文献中心；真实 OCR/HTR 模型未接入 |
| 证据网络 | 家谱/档案/DNA/AI 假设/命题/冲突六轨 | 产品核心优势 |
| 本地安全 | DNA AES-256-GCM + PBKDF2、授权记录、隐私审计 | 方向正确 |

## 4. 两个必须专门整改的数据问题

### 4.1 DNA 匹配聚类不得过度解释

`scripts/uRoot/dna/analysis.py` 的 `cluster_matches()` 以共享匹配边的连通分量聚类。一个连通分量**不一定对应单一共同祖先支系**：间接连接、内婚制与家谱坍缩都会把不同支系连成同一分量。

- 0.0.8 起，界面与文档中统一标注为「共享匹配关系群组（shared match relationship group）」，**禁止**标注「已识别共同祖先」。
- 在 `spec/open-research-data-hub.md`、DNA 规格与审计报告中明确语义并记录为已知局限。
- 不改动现有确定性算法行为（保持 0.0.7 兼容），只改解释口径与测试断言。

### 4.2 Shared cM 参考版本引用不一致

`scripts/uRoot/dna/constants.py` 当前写：

```
RELATIONSHIP_REFERENCE_VERSION = "isogg-shared-cm-screening-2024"
RELATIONSHIP_REFERENCE_SOURCE = "ISOGG Autosomal DNA statistics / Shared cM Project approximate ranges (screening envelope only; overlapping ranges are not probabilities)"
```

在线核查（The Genetic Genealogist 首页，2026-12-29）显示公开 Shared cM Project 页面列出的最新项目文章仍为 **Version 4.0，2020 年 3 月发布**，包含近 60,000 份用户提交；未找到「ISOGG / Shared cM Project 2024 官方数据集」的公开出处。因此当前自行整理的区间**不能**冠以官方 2024 数据集之名。

0.0.8 整改：
- 把版本标识改为诚实描述：`uroot-internal-screening-envelope-v1`（标注「人工整理的粗略筛查区间，非 Shared cM Project 官方数据表」）。
- 新增 `RELATIONSHIP_REFERENCE_PROVENANCE`：记录来源项目 v4.0 (2020-03, ~60,000 submissions)、统计口径、非唯一关系声明与「禁止产生虚假概率」。
- 保留现有 `RELATIONSHIP_REFERENCE` 数值 `unique: False` 语义，不伪造各关系观察样本数与概率分布。
- 详见 [06_DNA_RESEARCH_SOURCE_PLAN.md](06_DNA_RESEARCH_SOURCE_PLAN.md) 与 [07_DATA_GAP_AND_QUALITY_AUDIT.md](07_DATA_GAP_AND_QUALITY_AUDIT.md)。

## 5. 公开网站与仓库一致性核验

- `docs/index.html`、`docs/sitemap.xml`、`docs/styles.css`、`docs/tokens.css`、`docs/robots.txt` 与 `brand/tokens.json` 一致，首页版本 0.0.7 与 `__version__` 一致。
- `apps/family-atlas` 构建产物由 Pages 工作流合并到 `/atlas/`，`docs/` 静态页合并到站点根。
- 一致性缺口：首页未展示任何公开数据目录/文献入口；GitHub 仓库描述仍倾向「工具箱与多角色研究引擎」，与首页/README 的「全球家族谱系与基因溯源研究平台」表述不完全一致，需在 0.0.8 一并归一。

## 6. 审计范围与诚实边界

- 已实际读取：`archives/`、`data/`、`reference/`、`reports/`、`spec/`、`scripts/uRoot/`、`scripts/uRoot/dna/`、`scripts/uRoot/research/`、`schema/`、`vault-template/`、`fixtures/`、`apps/family-atlas/`、`docs/`、`.github/workflows/`、`AGENTS.md`、`README.md`、`CHANGELOG.md`、`brand/tokens.json`、`requirements.txt`。`literature/` 不存在（已记录）。
- 本次在线抽查：CBDB API 授权条款页（确认 2026-08-20 生效、单机版范围内 CC BY-NC-SA 4.0、超出禁止公开查询服务）、Shared cM Project v4.0 版本线索。其余外部资源依据用户提供的审计材料建索引，标注 `desk_checked`、`last_verified: null`，**不写「已向机构核实」**。
- 基线测试：`pytest 126 passed`；`validate-repo`、`validate-vault`、`validate-archives`、`validate-prompts`、`privacy-audit-repo`、`validate-research`、`validate-dna` 全 PASS。
