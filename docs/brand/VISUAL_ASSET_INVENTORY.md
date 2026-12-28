# uRoot 视觉资产清单 / Visual Asset Inventory（0.0.4）

## Logo（唯一源 `brand/assets/logo/`，同步副本 `docs/assets/brand/`）
| 文件 | 用途 |
|---|---|
| `logo-symbol.svg` | U 型根脉图形标 |
| `logo-horizontal.svg` | 横版：网站顶部、产品导航 |
| `logo-stacked.svg` | 竖版：宣传物料、启动界面 |
| `logo-white.svg` | 纯白反色：深色背景 |
| `logo-dark.svg` | 单色深海军蓝：文件、印刷、文档 |
| `favicon.svg` | 浏览器图标（同步至 `apps/family-atlas/public/favicon.svg`） |
| `app-icon.svg` | PWA / App 图标矢量源 |

## 社交
- `brand/assets/social/og-image.svg`（同步 `docs/assets/brand/og-image.svg` 与 `apps/family-atlas/public/og-image.svg`）。

## PWA PNG（由 `scripts/sync-brand.py` 按统一 U 型标志重绘，位于 `apps/family-atlas/public/`）
- `icon-192.png`、`icon-512.png`、`icon-maskable-192.png`、`icon-maskable-512.png`、`apple-touch-icon.png`。

## 插画与可视化（`docs/assets/`）
| 文件 | 内容 |
|---|---|
| `hero-roots.svg` | 原创研究场景：档案文献 → 人物识别 → 家族关系 → 证据验证 → 全球脉络，纯虚构 |
| `architecture.svg` | 六层研究引擎架构图，统一配色 |
| `gps-ladder.svg` | GPS 五级证据阶梯，五级专属色 + 图标 + 文字 |

## 设计 Token
- 唯一源：`brand/tokens.json`、`brand/design-tokens.css`。
- 生成副本：`docs/tokens.css`、`apps/family-atlas/src/tokens.css`（禁止手工编辑）。
- 规范与同步流程：`brand/BRAND_GUIDELINES.md`。

## 图标体系
- 主站与 Atlas 统一 Lucide 风格：线宽 1.8px、圆角端点、16/20/24/32px、颜色继承。
- Atlas 品牌标记从通用树图标改为统一 U 型根脉 Symbol（`apps/family-atlas/src/main.tsx`）。
