# uRoot 视觉资产清单 / Visual Asset Inventory（0.0.6）

## Logo：定制花体 R（R Lettermark）
唯一源 `brand/assets/logo/`，同步副本 `docs/assets/brand/`。同一字形家族包含完整花体 R（≥64px）与小尺寸简化 R（16–48px / favicon / App 图标）。

| 文件 | 用途 |
|---|---|
| `logo-symbol.svg` | 完整花体 R 图形标（主标志、报告、书籍） |
| `logo-symbol-small.svg` | 小尺寸简化 R（favicon / App 图标派生源） |
| `logo-symbol-white.svg` | 白色反色完整 R（深色背景） |
| `logo-symbol-blue.svg` | 档案蓝完整 R |
| `logo-symbol-small-white.svg` | 白色反色简化 R（小尺寸 PNG 导出） |
| `logo-symbol-small-blue.svg` | 档案蓝简化 R（小尺寸 PNG 导出） |
| `logo-horizontal.svg` | 横版：网站顶部、产品导航 |
| `logo-stacked.svg` | 竖版：宣传物料、启动界面 |
| `logo-white.svg` | 纯白反色横版：深色背景 |
| `logo-dark.svg` | 单色深海军蓝横版：文件、印刷、文档 |
| `logo-blue.svg` | 档案蓝单色横版 |
| `favicon.svg` | 浏览器图标（深蓝圆角方 + 白色简化 R；同步至 `apps/family-atlas/public/favicon.svg`） |
| `app-icon.svg` | PWA / App 图标矢量源（圆角方 + 白色简化 R） |
| `app-icon-maskable.svg` | Maskable / Apple Touch 图标源（满版底 + 白色简化 R） |
| `logo-preview.svg` | 品牌资产预览板（同步 `docs/assets/brand/logo-preview.svg` / `.png`） |
| `png/symbol-navy-{16,24,32,48}.png` | 小尺寸简化 R（透明底深海军蓝） |
| `png/symbol-navy-{64,128,192,512}.png` | 完整花体 R（透明底深海军蓝） |
| `png/symbol-white-{32,64}.png` | 白色反色简化 R |
| `png/symbol-blue-{32,64}.png` | 档案蓝简化 R |

## 社交
- `brand/assets/social/og-image.svg`（同步 `docs/assets/brand/og-image.svg` 与 `apps/family-atlas/public/og-image.svg`）。

## PWA PNG（由 `scripts/sync-brand.py` 经 resvg-py 从 SVG 源栅格化，位于 `apps/family-atlas/public/`）
- `icon-192.png`、`icon-512.png`（来自 `app-icon.svg`）。
- `icon-maskable-192.png`、`icon-maskable-512.png`、`apple-touch-icon.png`（来自 `app-icon-maskable.svg`）。

## 插画与可视化（`docs/assets/`）
| 文件 | 内容 |
|---|---|
| `hero-roots.svg` | 原创研究场景：档案文献 → 人物识别 → 家族关系 → 证据验证 → 全球脉络，纯虚构（非品牌 Logo） |
| `architecture.svg` | 六层研究引擎架构图，统一配色 |
| `gps-ladder.svg` | GPS 五级证据阶梯，五级专属色 + 图标 + 文字 |

## 设计 Token
- 唯一源：`brand/tokens.json`、`brand/design-tokens.css`。
- 生成副本：`docs/tokens.css`、`apps/family-atlas/src/tokens.css`（禁止手工编辑）。
- 规范与同步流程：`brand/BRAND_GUIDELINES.md`。

## 图标体系
- 主站与 Atlas 统一 Lucide 风格：线宽 1.8px、圆角端点、16/20/24/32px、颜色继承。
- 品牌标记：主站导航内联完整花体 R（`docs/index.html`），工作台侧栏内联简化 R（`apps/family-atlas/src/main.tsx`），均来自同一 R 字形家族。
- 功能性家族树图标、关系节点与研究流程插画不属于品牌 Logo，保持独立。
- 0.0.4 历史审计文档（`BRAND_AUDIT.md`、`BRAND_RELEASE_AUDIT.md`、`IMPLEMENTATION_ROADMAP.md` 等）记录当时 U 型根脉阶段，作为历史保留；现行规范以本文件与 `brand/BRAND_GUIDELINES.md` 为准。
