# 当前状态审计 / Current State Audit

> 审计基线：`uRoot 0.0.2`（2026-12-28），以仓库 `main` 分支源码、文档与 GitHub Actions 配置为依据。
> 状态口径：**已实现 / 部分实现 / 仅有基础设施 / 尚未实现 / 需真机验证**。
> 诚实声明：本次审计为源码与构建产物核验；未在 iPhone / iPad / Android 真机运行的验收一律标注「需真机验证」，构建与自动化测试不冒充真机结果。

## 1. 仓库实测统计

| 项目 | 实测数量 | 证据位置 |
|---|---|---|
| 档案指南 | 45 篇（24 保留 + 21 新增）+ README | `archives/` |
| 编号提示词 / 复核卡 / 用户模板 | 21 / 21 / 4 | `prompts/`, `review-cards/` |
| 研究引擎 Python 模块 | 20 | `scripts/uRoot/research/` |
| AI 角色 YAML | 8（T01–T08） | `agents/roles/` |
| 研究报告 Schema | 4 | `schema/research/` |
| 规格文档 / 报告 | 19 / 10 | `spec/`, `reports/` |
| Python 测试模块 | 13 | `scripts/tests/` |
| Family Atlas TS/TSX 源文件 | 7 | `apps/family-atlas/src/` |
| GitHub Actions | 3 | `.github/workflows/` |

## 2. 分层状态评估

### 2.1 研究与知识底座 —— 已实现（强）
- **已实现**：14 类实体 Markdown/YAML 模型、原始值/规范化值分离、证据三级、研究状态六级、非亲生关系类型、45 篇档案指南、21 提示词+复核卡、GEDCOM 7.0.18 / 5.5.1 导出与校验、隐私审计、6 项仓库/库校验器。
- **证据**：`scripts/uRoot/vault.py`、`scripts/uRoot/gedcom.py`、`scripts/uRoot/dates.py`、`scripts/uRoot/privacy.py`。

### 2.2 AI Research Engine —— 已实现（强）
- **已实现**：六层架构、8 个模型无关角色（`model_agnostic: true`、`can_modify_master_vault: false`）、GPS 五级证据评级、来源独立性并查集、Case 双模式、DAG 有界并发、断点恢复、Proposed Patch 人工审批链、红队 9 字段反证、36 Evals、A/B/C 三虚构家族 E2E、中文文献专项与离线 Heritage 报告。
- **诚实边界**：本地执行为 `local_deterministic_simulation`；外部盲评未执行，仅产出未执行材料包。见 `CHANGELOG.md` 与 `reports/`。

### 2.3 Family Atlas（Web / PWA）—— 部分实现 → 0.0.2 大幅补齐
- **0.0.1 基线（审计时实测）**：React 19 + TypeScript + Vite；GEDCOM 导入、Vault Markdown 只读 frontmatter 导入、家族邻接视图、时间线、迁徙记录、档案来源、IndexedDB 单 `current` 工作区（未加密）、Manifest（仅 SVG 图标）、Service Worker（仅静态资源缓存）。
- **0.0.2 已补齐**：
  - PWA：192/512 PNG、maskable、Apple Touch Icon、完整 Manifest、安装提示、SW 更新提示；
  - 响应式：移除 `min-width:360px`、320px 无横向溢出、移动端底部导航、44px 触控目标、Light/Dark 设计系统；
  - 文件交换：ZIP 导入导出、预览与安全限制；
  - 数据安全：多工作区、Web Crypto AES-GCM 加密、`.uroot` 带版本加密备份、schemaVersion:1 无损迁移；
  - 功能：多代家族树、迁徙证据视图、人物档案增强、Family Story（史实/传说分区）。
- **需真机验证**：iOS Safari / Android Chrome 安装、离线启动、系统文件选择器与分享。

### 2.4 多端与发布体系
- **已实现（0.0.2）**：统一 GitHub Actions Pages 发布（主站 + `/atlas/` 合并产物）、部署后 smoke test、主站工作台入口。
- **尚未实现**：Capacitor 原生 iOS / Android 安装包（P6）、端到端加密云同步（P7）。
- **需真机验证**：全部移动端验收项。

## 3. 关键风险（按严重度）

| 风险 | 状态 | 说明 |
|---|---|---|
| 客户端保存副本未加密 | 0.0.2 已缓解 | 新增可选本地加密与 `.uroot` 加密备份；未加密旧副本仍可无损迁移 |
| 单一 `current` 工作区 | 0.0.2 已解决 | 升级为多工作区（独立 ID、版本、加密与备份状态） |
| `showDirectoryPicker()` 在 Safari/iOS 不支持 | 0.0.2 已缓解 | 提供 ZIP 与多选 .md 通用通道 |
| 主站与 Atlas 发布割裂 | 0.0.2 已解决 | 统一 Actions 发布到 `/atlas/` |
| 移动端导航隐藏无替代 | 0.0.2 已解决 | 底部导航 + 抽屉 |

## 4. 结论

uRoot 的研究底座与证据治理已达到专业研究系统水准；0.0.2 把「多端产品化」从基础推进到可安装、可离线、可加密备份的 PWA 阶段。下一步按 `IMPLEMENTATION_ROADMAP.md` 进入真机验收与 Capacitor 原生封装。
