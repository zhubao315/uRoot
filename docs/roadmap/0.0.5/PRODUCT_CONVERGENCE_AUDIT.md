# uRoot 0.0.5 · 产品收敛总审计（Prompt 01）

> 状态：`0.0.5` 规划阶段 · 只读审计 · 未改动任何业务代码或品牌资产
> 基线：`9454ef6`（0.0.4，`__version__ = "0.0.4"`，`SCHEMA_VERSION = "1.0"`）
> 审计范围：`docs/`、`apps/family-atlas/`、`scripts/uRoot/research/`、`agents/roles/`、`spec/`、`brand/`、`.github/workflows/`、`README*.md`、`CHANGELOG.md`、`reports/`

## 1. 一句话结论

0.0.4 已经完成了**品牌视觉层**的统一（唯一品牌源 `brand/tokens.json`、U 型根脉标志、统一配色与 SEO），但**产品命名层与入口层尚未收敛**：面向用户页面仍把 `Family Atlas` 作为独立产品名展示，且主页存在 4 处以上重复入口。0.0.5 的核心不是重写引擎或数据层，而是把「一个平台 + 一个工作台」的事实真正落实到名称、路由、PWA 与文档上。

## 2. 0.0.5 三条铁律（来自产品决策）

| 编号 | 铁律 | 含义 |
|---|---|---|
| C1 | 只保留一个品牌：`uRoot` | 用户可见界面一律 `uRoot`，不再出现并列品牌词 |
| C2 | 只保留一个产品：`uRoot 全球寻根研究平台` | 首页定位、README、SEO 统一此称谓 |
| C3 | 只保留一个工作台：`uRoot 研究工作台` | `Family Atlas` 不再作为用户可见独立产品名 |

## 3. 边界约束（必须遵守）

1. **保留 `/uRoot/atlas/` 兼容路径，不把 `/atlas/` 重定向到根目录**——保证旧书签、已安装 PWA、IndexedDB、工作区、`.uroot` 加密备份与 Service Worker 不失效。
2. **不做不加区分的全局字符串替换**——历史 `CHANGELOG.md`、0.0.2–0.0.4 路线图与品牌审计文档记录真实历史，保持原样；技术目录 `apps/family-atlas` 可评估迁移，但须逐项保护数据契约。
3. **不重写引擎与数据层**——Python 研究引擎、Markdown/YAML Vault、24 篇保留指南 sha256、GEDCOM 契约均不受影响。
4. **诚实区分四类执行**：真实 AI 调用 / 确定性模拟 / 外部任务包 / 人工执行，任何文档不得把模拟写成真实 AI。

## 4. 现状分层诊断

| 层 | 0.0.4 状态 | 0.0.5 需要处理 |
|---|---|---|
| 品牌视觉层 | ✅ 已统一（tokens、Logo、配色、插画） | 仅需把 `brand/tokens.json` 的 `chinese` 字段与版本对齐 |
| 产品命名层 | ❌ 未收敛（用户可见 `Family Atlas` 独立产品名） | P0：全量改为「uRoot 研究工作台」 |
| 入口/路由层 | ⚠️ 重复（主页 4+ CTA、页脚、导航） | P0：收敛为单一主入口 + 保留 `/atlas/` 兼容 |
| PWA 层 | ❌ 未收敛（`name`/`short_name`/`title`/`apple-mobile-web-app-title` 含 Family Atlas） | P0：统一为 uRoot，保持 `id`/`start_url`/`scope` 不变 |
| 技术目录层 | ⚠️ `apps/family-atlas` | P1：评估迁移至 `apps/workbench`，非必需，禁止全局替换 |
| 引擎/数据层 | ✅ 稳定（6 校验 + 98 pytest + 27 Atlas tests） | 不触碰 |
| AI 集成层 | ⚠️ 仅确定性模拟 + 外部任务包 | P2（0.0.6+）：真实 AI 调用与本地运行时 |

## 5. 关键发现（按严重度）

### P0 · 必须在本版本消除
- `docs/index.html` 7 处用户可见 `Family Atlas` 独立产品名（meta description、L73、L101、L106、L175、L268、L334），另有 L244「05 Atlas 衔接」。
- `apps/family-atlas/public/manifest.webmanifest`：`"name"`、`"short_name"` 仍为 `Family Atlas`。
- `apps/family-atlas/index.html`：`<title>`、meta description、`apple-mobile-web-app-title` 仍为 Family Atlas。
- `apps/family-atlas/src/main.tsx`：至少 9 处用户可见文案（sidebar aria-label、breadcrumb、eyebrow、save-dialog、footer、迁徙说明等）含 Family Atlas。
- 主页「一个平台，四个研究入口」标题下实际是 4 张门户卡，与「只保留一个工作台」的收敛方向存在表述张力，需重写为「一个平台，一个研究工作台」+ 能力入口。

### P1 · 评估后决定
- `apps/family-atlas/` 技术目录迁移到 `apps/workbench/`：涉及 `pages.yml`、`family-atlas.yml`、`sync-brand.py`、`test_brand_sync.py`、`package.json`、`.gitignore`，以及 `sw.js` 缓存版本。迁移收益是命名彻底一致，风险是破坏既有部署与本地副本认知；建议 0.0.5 先**保留目录、统一显示名**，把目录迁移列为独立可选变更。
- `.github/workflows/family-atlas.yml` 与 `pages.yml` 双重构建：前者是 PR/路径 push 校验、后者是 Pages 发布，职责不同，非重复发布，但 workflow 名称 `Family Atlas` 应改名。

### 历史 · 保留不改
- `CHANGELOG.md`、`docs/roadmap/0.0.2–0.0.4 文档`、`docs/brand/*`、`reports/final-integration-audit.md`、`spec/*` 中的 `Family Atlas` 均为真实历史记录，按 C2 约束保留。

## 6. 建议执行顺序

1. **Prompt 01（本轮）**：完成 6 份审计文档，锁定命名/路径/兼容/保护清单。
2. **Prompt 02（下一轮）**：按 `ROUTE_AND_NAMING_INVENTORY.md` 执行用户可见名称、PWA、页面 Title、SEO、workflow 名称统一；保留 `/atlas/` 与全部数据契约。
3. **全量回归**：6 校验 + Python pytest + Atlas typecheck/tests/build + Pages smoke test + 线上资源校验。
4. **0.0.6+**：工作台能力整合、Local Research Runtime、AI Research Engine 2.0、多模态档案、证据知识图谱、AI 治理与评测（见 `TARGET_ARCHITECTURE.md`）。

## 7. 诚实边界

- 本审计基于本地工作区 `9454ef6` 静态盘点与 grep 分类，未做真机验收。
- 真机（iPhone/iPad/Android/PC）与 Playwright 多视口截图回归仍为「待真机验证」。
- 真实 AI 调用尚未实现；当前 `scripts/research` 为 `local_deterministic_simulation`，外部任务包为人工/外部执行桥接。
