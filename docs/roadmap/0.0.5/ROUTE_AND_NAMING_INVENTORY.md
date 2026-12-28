# uRoot 0.0.5 · 路由与命名全量盘点（Prompt 01）

> 基线：`9454ef6`（0.0.4）
> 说明：本文档中的行号为审计基线 `9454ef6` 时的位置；Prompt 02 执行后行号可能因增删而变化，以内容匹配为准。
> 方法：`grep -rniIl "family atlas" / "family-atlas" / "/atlas/"`（排除 `.git`、`node_modules`、`dist`），逐文件人工分类。
> 动作码：`RENAME` = 0.0.5 改为统一名称；`KEEP-COMPAT` = 兼容路径/契约保留；`TECH-OPTIONAL` = 技术目录/脚本评估后决定；`HISTORY` = 历史记录保留不改。

## 1. 路由与 URL 清单

| 路径 | 当前含义 | 0.0.5 动作 | 说明 |
|---|---|---|---|
| `/uRoot/` | 主站首页（`docs/index.html`） | `RENAME`（文案） | 路径不变，统一品牌与工作台称谓 |
| `/uRoot/atlas/` | 研究工作台 PWA（`apps/family-atlas/dist` → `_site/atlas`） | `KEEP-COMPAT` | **保留兼容路径，不重定向到根目录**；页面内显示名改为「uRoot 研究工作台」 |
| `/uRoot/workbench/` | 尚未存在 | `TECH-OPTIONAL`（0.0.5 不新增） | 新增前必须评估 Pages、旧 PWA、IndexedDB、`.uroot` 备份、Service Worker 与 smoke test |
| `/uRoot/tokens.css`、`assets/brand/*`、`sitemap.xml`、`robots.txt` | 品牌与 SEO 资产 | `KEEP-COMPAT` | 0.0.4 已统一，仅同步版本号 |

## 2. 用户可见名称清单（P0 · `RENAME`）

### 2.1 `docs/index.html`（主站首页，10 处）

| 行 | 当前内容 | 目标 |
|---|---|---|
| 7 | meta description「…与 Family Atlas 多端工作台」 | 「…与 uRoot 研究工作台」 |
| 100 | `<h2>一个平台，四个研究入口</h2>` | 「一个平台，一个研究工作台」或「一个平台，研究入口一览」 |
| 101 | 「Family Atlas 是 uRoot 旗下的研究工作台。」 | 「uRoot 研究工作台是本地优先的多端研究界面。」 |
| 106 | `<h3>Family Atlas ↗</h3>` | `<h3>uRoot 研究工作台 ↗</h3>` |
| 175 | 「可与 Family Atlas 本地联动」 | 「可与 uRoot 研究工作台本地联动」 |
| 244 | figcaption「05 Atlas 衔接」 | 「05 工作台衔接」 |
| 267 | 「用 Family Atlas 本地浏览与记录」 | 「用 uRoot 研究工作台本地浏览与记录」 |
| 268 | `<a href="atlas/">进入 Family Atlas →</a>` | `<a href="atlas/">进入 uRoot 研究工作台 →</a>` |
| 334 | 页脚 `<a href="atlas/">Family Atlas</a>` | `<a href="atlas/">uRoot 研究工作台</a>` |
| 73 | `<a … href="atlas/">进入 Family Atlas ↗</a>` | `<a … href="atlas/">进入研究工作台 ↗</a>` |

> 保留：`L21 apple-touch-icon href="atlas/apple-touch-icon.png"`、`L52 href="atlas/"`、其余 `href="atlas/"` 路径（均为兼容路径）。

### 2.2 `apps/family-atlas/index.html`（3 处）

| 行 | 当前内容 | 目标 |
|---|---|---|
| 8 | meta description「uRoot Family Atlas：…」 | 「uRoot 研究工作台：…」 |
| 11 | `apple-mobile-web-app-title content="Family Atlas"` | `content="uRoot"` |
| 19 | `<title>uRoot Family Atlas · 全球寻根研究工作台</title>` | `<title>uRoot · 全球寻根研究平台</title>`（或 `uRoot 研究工作台 · 全球寻根研究平台`，与主站 Title 策略一致） |

### 2.3 `apps/family-atlas/public/manifest.webmanifest`（PWA）

| 字段 | 当前 | 目标 | 保护 |
|---|---|---|---|
| `name` | `uRoot Family Atlas · 全球寻根研究工作台` | `uRoot · 全球寻根研究平台` | — |
| `short_name` | `Family Atlas` | `uRoot` | — |
| `description` | 「在本地浏览可追溯的家族关系…」 | 「uRoot 研究工作台：在本地浏览可追溯的家族关系…」 | — |
| `id` / `start_url` / `scope` | `"./"` | **不变** | 保护已安装 PWA 身份 |
| `icons` / `shortcuts` | 统一 U 型图标 | **不变** | 0.0.4 已统一 |

### 2.4 `apps/family-atlas/src/main.tsx`（用户可见文案，9+ 处）

| 行 | 当前内容 | 目标 |
|---|---|---|
| 547 | `aria-label="Family Atlas 工作区"` | `aria-label="uRoot 研究工作台"` |
| 548 | `aria-label="uRoot Family Atlas 首页"` | `aria-label="uRoot 首页"` |
| 563 | `aria-label="Family Atlas 功能导航"` | `aria-label="uRoot 研究工作台导航"` |
| 594 | breadcrumb `<strong>Family Atlas</strong>` | `<strong>研究工作台</strong>` |
| 605 | eyebrow `FAMILY ATLAS / 全球家族探索` | `UROOT WORKBENCH / 全球家族探索` |
| 672 | `?? 'Family Atlas'` | `?? '研究工作台'` |
| 728 | save-dialog「Family Atlas 会将…」 | 「uRoot 研究工作台会将…」 |
| 748 | footer「Family Atlas <i>Preview</i>」 | 「uRoot 研究工作台 <i>Preview</i>」 |
| 983 | 「Family Atlas 不会自动搜索或猜测坐标」 | 「uRoot 研究工作台不会自动搜索或猜测坐标」 |

> 保留：`L560 brand-copy`<strong>uRoot</strong> + `GLOBAL GENEALOGY RESEARCH`、`localStorage key 'uroot-theme'`、`uRoot-vault.yml` 识别、`.uroot` 备份提示、`uRoot` 相关错误文案——均已统一。

## 3. 文档与门面清单（P0/P1）

| 文件 | 命中 | 动作 | 备注 |
|---|---|---|---|
| `README.md` | L9、L17、L19 等 | `RENAME`（门面描述） | 「研究工作台（Family Atlas PWA）」→「uRoot 研究工作台 PWA」；技术路径 `apps/family-atlas` 可保留并注明兼容 |
| `README_EN.md` | L9、L17 | `RENAME` + 修正 | L17「IndexedDB copies are unencrypted」已过时（0.0.2 起支持 AES-GCM），同步修正 |
| `apps/README.md` | 全文 | `RENAME` | 「Family Atlas」→「uRoot 研究工作台」，并说明家族故事、加密备份等已实现项（当前描述过时） |
| `apps/family-atlas/README.md` | 全文 | `RENAME`（标题/称谓） | 保留技术路径与数据契约说明 |
| `docs/assets/architecture.svg` | 第 05 层 | `RENAME` | 「Family Atlas 衔接」→「uRoot 研究工作台衔接」 |
| `docs/sitemap.xml` | `/atlas/` | `KEEP-COMPAT` | 路径保留，可补充 `<loc>` 标题语义无需改 |
| `brand/tokens.json` | `brand.chinese`、`brand.version` | `RENAME` | `chinese`: 「全球寻根研究」→ 与「全球寻根研究平台」对齐；`version`: `0.0.4` → `0.0.5`；需重跑 `scripts/sync-brand.py` |

## 4. 技术目录与脚本清单（`TECH-OPTIONAL` · 0.0.5 默认保留）

| 文件 | 命中 | 动作 | 风险 |
|---|---|---|---|
| `apps/family-atlas/`（目录名） | 路径 | `TECH-OPTIONAL` | 改名将影响 `pages.yml`、`family-atlas.yml`、`sync-brand.py`、`test_brand_sync.py`、`package.json`、`.gitignore` 及用户认知；**0.0.5 建议保留目录，仅统一显示名** |
| `.github/workflows/pages.yml` | 路径/step 名 | `RENAME`（step 名）+ `KEEP-COMPAT`（路径） | 「Install Atlas dependencies / Build Family Atlas」→「Install Workbench dependencies / Build uRoot Workbench」；`_site/atlas` 与 smoke test `atlas/` 保留 |
| `.github/workflows/family-atlas.yml` | workflow `name` | `RENAME` | `name: Family Atlas` → `name: uRoot Workbench CI`；路径过滤器保留 |
| `scripts/sync-brand.py` | 输出路径 | `KEEP-COMPAT` | 仍同步到 `apps/family-atlas/src/tokens.css` |
| `scripts/tests/test_brand_sync.py` | 断言路径 | `KEEP-COMPAT` | 路径断言保留 |
| `scripts/uRoot/research/interop.py`、`report_writer.py`、`scripts/tests/contract_check.py` | 技术术语 | `KEEP-COMPAT`（可选文案统一） | 属引擎/契约内技术语义，非用户可见产品名 |
| `.gitignore` | 路径 | `KEEP-COMPAT` | 与目录一致 |

## 5. 历史记录清单（`HISTORY` · 保留不改）

- `CHANGELOG.md`（0.0.1–0.0.4 真实发布历史）
- `docs/roadmap/CURRENT_STATE_AUDIT.md`、`IMPLEMENTATION_ROADMAP.md`、`ACCEPTANCE_CRITERIA.md`、`TECH_DEBT_REGISTER.md`、`0.0.3-COMPETITIVE_MATRIX.md`
- `docs/brand/BRAND_AUDIT.md`、`BRAND_POSITIONING.md`、`DESIGN_SYSTEM_SPEC.md`、`RESPONSIVE_DESIGN_SPEC.md`、`INFORMATION_ARCHITECTURE.md`、`VISUAL_ASSET_INVENTORY.md`、`IMPLEMENTATION_ROADMAP.md`、`BRAND_RELEASE_AUDIT.md`
- `docs/RELEASE_CHECKLIST.md`（0.0.2 流程记录，可增补 0.0.5 命名校验项，不改历史描述）
- `reports/final-integration-audit.md`
- `spec/agentic-research-architecture.md`、`spec/upstream-integration-plan.md`
- `THIRD_PARTY_NOTICES.md`、`AGENTS.md`

> 依据：0.0.5 铁律「不做不加区分的全局字符串替换，历史 CHANGELOG 保留真实历史」。

## 6. 重复入口盘点

| 入口 | 位置 | 处理 |
|---|---|---|
| Hero 主 CTA「进入研究工作台 ↗」 | `docs/index.html:52` | 保留为主入口 |
| Hero 次 CTA「进入 Family Atlas ↗」 | `docs/index.html:73` | 改文案或合并，避免与主 CTA 重复 |
| 门户卡主卡「Family Atlas ↗」 | `docs/index.html:104-108` | 改为「uRoot 研究工作台 ↗」，作为能力门户首卡 |
| 快速开始卡「进入 Family Atlas →」 | `docs/index.html:268` | 改文案，保留教学分流 |
| 页脚「Family Atlas」 | `docs/index.html:334` | 改为「uRoot 研究工作台」 |
| `apps/README.md` / `apps/family-atlas/README.md` | 文档 | 统一称谓 |

## 7. 保护清单（改名/迁目录时零容忍）

1. `/uRoot/atlas/` 路径与 Pages 合并结构（`_site/atlas`）。
2. PWA `manifest` 的 `id`/`start_url`/`scope` = `"./"`。
3. IndexedDB 数据库名、对象存储与工作区记录结构（`local-store.ts`、`workspaces.ts`）。
4. `.uroot` 加密备份格式与 AES-GCM + PBKDF2 解密兼容（`.uroot` 文件头、完整性摘要）。
5. Service Worker 缓存名与更新提示（`sw.js` v3 → 若改显示名可平滑升版但不清空用户数据缓存策略）。
6. GEDCOM 契约测试（`contract_check.py`、`contract.test.ts`）与 24 篇保留指南 sha256。
7. `brand/tokens.json` 单源同步链路（改后必须重跑 `scripts/sync-brand.py` 并确认 `test_brand_sync.py` 通过）。
