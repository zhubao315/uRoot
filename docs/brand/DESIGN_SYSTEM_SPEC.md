# uRoot 设计系统规格 / Design System Spec（0.0.6）

完整规范见 `brand/BRAND_GUIDELINES.md`；颜色/字体/间距/证据状态唯一源见 `brand/tokens.json`。
本文件给出实现层面的约束。

## 单一资源源与同步
```
brand/tokens.json  ──scripts/sync-brand.py──┬─> brand/design-tokens.css
                                            ├─> docs/tokens.css
                                            └─> apps/family-atlas/src/tokens.css
brand/assets/logo/ ──scripts/sync-brand.py──┬─> docs/assets/brand/（15 个 SVG + logo-preview.png）
                                            ├─> apps/family-atlas/public/favicon.svg + og-image.svg
                                            └─> resvg-py 栅格化 PWA PNG 图标 + brand/assets/logo/png/ 多尺寸导出
```
禁止在 `docs/` 或 `apps/family-atlas/` 手工维护独立颜色变量与 Logo。Atlas 的 `--navy/--blue/--green/...` 仅是绑定到 `--ur-*` 的语义别名。PNG 必须由 `resvg-py` 从 SVG 源栅格化，缺少依赖时 `sync-brand.py` 明确报错退出，禁止用 Pillow 手绘或保留旧图标。

## 品牌标志：R Lettermark（0.0.6 起）
- 唯一核心符号：原创定制花体大写 **R**（`brand/assets/logo/logo-symbol.svg`），路径绘制、不依赖字体。
- 两个光学版本同一字形家族：完整花体 R（≥64px、报告/书籍/主标志）与简化 R（`logo-symbol-small.svg`，16–48px、favicon、App 图标）。
- 主站导航内联完整 R（`docs/index.html`）；工作台侧栏内联简化 R（`apps/family-atlas/src/main.tsx`）；favicon 与 PWA 图标为深蓝圆角方/满版底 + 白色简化 R。
- 功能性家族树图标、关系节点与研究流程插画不属于品牌 Logo，不得替换为 R。
- 旧 U 型根脉图形已于 0.0.6 全面退役，不再被任何用户界面或 PWA 图标引用。

## 语义色（Light）
| Token | 色值 | 语义 |
|---|---|---|
| `--ur-primary` | `#14243B` | 深海军蓝，主品牌/页脚/代码底 |
| `--ur-interactive` | `#3474B8` | 档案蓝，交互/链接/强调 |
| `--ur-verified` | `#39816F` | 传承绿，已核验/可靠 |
| `--ur-cool-white` | `#F7F9FC` | 冷白背景 |
| `--ur-white` | `#FFFFFF` | 卡片白 |
| `--ur-slate` | `#667085` | 石板灰，次要文字 |
| `--ur-amber` | `#C18A3C` | 档案提示/可能 |
| `--ur-conflict` | `#C94F55` | 矛盾/已否 |
| `--ur-unknown` | `#8793A5` | 待考/未知 |

## GPS 五级证据状态
`Proven #39816F` / `Probable #3474B8` / `Possible #C18A3C` / `Unresolved #8793A5` / `Disproven #C94F55`。
状态不只靠颜色区分，必须同时提供图标（✓ / i / ? / — / ×）与文字标签；主站、Atlas、架构图、证据图复用同一规则。

## 暗色模式
Atlas 支持 Light / Dark / System（`data-theme`），主站遵循系统 `color-scheme`。暗色下各语义色由 Atlas 内部覆盖，保持同语义一致性。

## 设计禁令
米黄/复古纸张背景、过多金色古铜、过度渐变、大面积阴影、3D 图标、风格不统一 Emoji、装饰大于内容的插画、把测试数量当品牌卖点。
