# uRoot 0.0.5 · 当前能力矩阵（Prompt 01）

> 基线：`9454ef6`（0.0.4）
> 分类原则：**已实现** = 有代码且有测试/校验支撑；**设计规格** = 仅有 spec/roadmap 文档；**确定性模拟** = 本地规则引擎执行，不调用真实模型；**外部任务包** = 导出供外部/人工执行并回传；**待真机验证** = 逻辑已实现但未在目标设备实测。

## 1. 能力总览

| 域 | 能力 | 状态 | 证据 |
|---|---|---|---|
| 数据底座 | 14 类 Markdown/YAML 实体、稳定 ID、原始值/规范值分离、证据三级、研究状态六级 | 已实现 | `spec/02_data_model.md`、`vault-template/`、`scripts/validate-vault` |
| 数据底座 | 24 篇原有国际档案指南逐字节保留 + sha256 内嵌校验 | 已实现 | `archives/`、`scripts/validate-archives` |
| 数据底座 | 21 篇新增华人档案指南（`desk_checked`，`last_verified: null`） | 已实现 | `archives/chinese/`、`README.md` |
| 提示词 | 21 编号提示词 + 21 复核卡 + 4 用户模板 | 已实现 | `prompts/`、`review-cards/`、`prompts/user-templates/` |
| 工具与校验 | JSON Schema、历法/姓名/地名辅助、OCR 流程、GEDCOM 7.0.18 & 5.5.1 导入导出校验、隐私审计、6 校验 + quality-report | 已实现 | `schema/`、`scripts/`、`scripts/tests/` |
| 研究引擎 | 六层 Global Genealogy AI Research Engine | 已实现（本地确定性模拟） | `scripts/uRoot/research/orchestrator.py`、`spec/agentic-research-architecture.md` |
| 研究引擎 | 8 个模型无关角色 YAML（`model_agnostic: true`，`can_modify_master_vault: false`） | 已实现 | `agents/roles/*.yaml`、`scripts/uRoot/research/roles.py` |
| 研究引擎 | GPS 五级证据评级（Proven/Probable/Possible/Unresolved/Disproven） | 已实现 | `scripts/uRoot/research/evidence.py`、`spec/gps-evidence-framework.md` |
| 研究引擎 | 来源独立性并查集、derived_from 传递链、sha256 归并 | 已实现 | `scripts/uRoot/research/evidence.py`、`spec/source-independence.md` |
| 研究引擎 | Research Case、DAG 有界 4 线程并发、断点恢复 | 已实现 | `scripts/uRoot/research/case.py`、`state.py` |
| 研究引擎 | Proposed Patch 安全链（风险分级/GPS 门槛/人工审批/备份/失败回滚/revert/merge_persons 永不自动） | 已实现 | `scripts/uRoot/research/patch.py` |
| 研究引擎 | 红队反证 9 字段、36 Evals、A/B/C 三虚构家族 E2E | 已实现 | `redteam.py`、`evals.py`、`eval_scenarios.py`、`e2e.py` |
| 研究引擎 | 中文文献九层、HTR、竖排、Pillow 多页 PDF | 已实现 | `docintel.py`、`pdf_report.py` |
| 研究引擎 | Heritage 离线三格式字段级在世者脱敏 | 已实现 | `heritage.py` |
| 研究引擎 | 外部任务包导出/回传 + `execution_attestation` + `needs_review` | 已实现（外部/人工执行桥接） | `tasks.py`、`orchestrator.py` |
| 0.0.3 增补 | GEDCOM 互操作保真审计、版本头校验、互操作矩阵（Gramps XML=`planned`） | 已实现 | `interop.py`、`test_interop.py`（6 passed） |
| 0.0.3 增补 | 证据与档案图像台账、负面检索记录、历史地名沿革 | 已实现 | `evidence_ledger.py`、`test_evidence_ledger.py`（11 passed） |
| 0.0.3 增补 | 移动端手势纯函数状态机（捏合/平移/长按/双击） | 已实现，真机待验证 | `gestures.ts`、`gestures.test.ts` |
| 0.0.4 品牌 | 唯一品牌源 `brand/tokens.json`、`sync-brand.py`、U 型根脉标志 7 版 | 已实现 | `brand/`、`scripts/sync-brand.py`、`test_brand_sync.py`（4 passed） |
| 0.0.4 品牌 | 主站十段信息架构、三张 SVG 重绘、SEO（robots/sitemap/OG） | 已实现 | `docs/index.html`、`docs/styles.css`、`docs/assets/*.svg` |
| 客户端 | GEDCOM / Vault Markdown / ZIP 只读导入 | 已实现 | `apps/family-atlas/src/gedcom.ts`、`vault-import.ts`、`vault-zip.ts` |
| 客户端 | 家族树、人物档案、时间线、来源、迁徙记录、家族故事草稿 | 已实现 | `main.tsx`、`story.ts` |
| 客户端 | IndexedDB 多工作区、Web Crypto AES-GCM + PBKDF2、`.uroot` 加密备份 | 已实现 | `local-store.ts`、`workspaces.ts`、`crypto.ts`、`zip.ts` |
| 客户端 | PWA 完整配置（192/512/maskable/Apple Touch、manifest、SW v3、离线） | 已实现 | `apps/family-atlas/public/` |
| 客户端 | 统一 tokens、Light/Dark、响应式三断点、移动端底部导航、缩放控件 | 已实现 | `tokens.css`、`styles.css`、`main.tsx` |
| 客户端 | Python ↔ TypeScript 共享 GEDCOM 契约测试 | 已实现 | `scripts/tests/contract_check.py`、`src/contract.test.ts` |
| 发布 | 统一 Pages（`docs/` + `apps/family-atlas/dist` → `_site/` + `/atlas/`） | 已实现 | `.github/workflows/pages.yml` |
| 发布 | Release workflow 幂等性（先 `gh release view`） | 已实现 | `.github/workflows/release.yml` |
| AI 集成 | 真实 LLM API 调用（本地或云端模型适配器） | **尚未实现** | 无 `api_key`/`openai`/`anthropic` 客户端；仅 `local_deterministic_simulation` |
| AI 集成 | Local Research Runtime（本地模型运行时） | **设计规格 / 0.0.6+** | 见 `TARGET_ARCHITECTURE.md`、`spec/agentic-research-architecture.md` |
| 互操作 | Gramps XML 导入导出 | **planned** | `interop.py:interop_matrix()` 诚实标注 |
| 多模态 | 档案图像在线识别、OCR/HTR 与证据知识图谱联动 | **设计规格 / 0.0.6+** | `docs/roadmap/0.0.3-COMPETITIVE_MATRIX.md` |
| 验收 | 真机（iOS/Android/PC）与 Playwright 多视口截图基线 | **待真机验证** | 文档均标注「待真机验证」 |

## 2. 0.0.4 回归实测基线

| 项 | 结果 |
|---|---|
| 6 校验（repo/vault/archives/prompts/privacy/research） | PASS（version=0.0.4，隐私 483 文件 0 PII，链接 736 检查 0 error） |
| Python pytest | 98 passed |
| Atlas typecheck + tests + build | 全绿（27 tests） |
| SVG/XML 合法性 | 20 项合法 |
| CI 四项（validate/release/pages/family-atlas） | 全 success |
| 线上主站与 12 项品牌资源 | HTTP 200 |

## 3. 能力结构判断

- **研究深度已具备，产品闭环未打通**：Python 引擎能力密集且测试充分，但它是命令行/文件驱动；客户端 Atlas 是只读可视化，两者仅通过 GEDCOM/Vault ZIP 文件交换，没有运行时双向通道。
- **「AI 寻根研究平台」名实之间存在唯一重大缺口**：真实 AI 调用。当前所有 AI 角色行为是确定性规则模拟 + 外部任务包人工执行。这是 0.0.6+ 的主攻方向，0.0.5 不承诺补齐。
- **0.0.5 的职责边界**：收敛命名与入口，不扩大能力宣称；把「已实现 / 设计规格 / 确定性模拟 / 外部任务包 / 尚未实现」的边界在用户可见页面讲清楚。
