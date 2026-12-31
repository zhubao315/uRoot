# uRoot 品牌视觉规范 / Brand Guidelines（1.0.0）

> 唯一品牌资源源：本目录 `brand/tokens.json`（颜色/字体/间距/证据状态）与 `brand/assets/logo/`（R Lettermark 矢量）。
> `docs/` 与 `apps/family-atlas/` 使用由 `scripts/sync-brand.py` 同步的生成副本，禁止手工维护多套不一致的颜色与 Logo。

## 品牌定位

- **uRoot · Global Genealogy & Genetic Research Platform**
- 中文：全球家族谱系与基因溯源研究平台
- 标语：让每一条家族线索，都有迹可循。
- 品牌核心：**Evidence · Heritage · Connection**
- 设计关键词：专业 · 可信 · 现代 · 全球化

## 品牌标识：定制花体大写 R（R Lettermark）

以拉丁字母大写 **R**（取自 Root）作为唯一核心品牌符号，原创路径绘制，不依赖任何现成字体。标志由三部分构成：

1. **斜主干（stem）**：带书法起笔与底部收笔，稳固且具书写韵律。
2. **书法字碗（bowl）**：高对比粗细笔画，右弧饱满、底部收细回到主干。
3. **舒展长尾（leg / swash）**：从主干与字碗交汇处斜下，末端上挑成细长收笔，呼应「路径 / 线索 / 传承」。

同一字形家族包含两个光学版本：

- **完整花体 R**：`logo-symbol.svg` — 主标志、报告、书籍、封面、社交图。
- **小尺寸简化 R**：`logo-symbol-small.svg` — 加粗笔画、更大字腔、去掉细线与长尾，用于 favicon、App 图标与 ≤48px 场景。

禁止在不同场景中改用不同字体或不同花体；禁止用普通衬线/斜体字体直接打出 R。

### 资产清单（唯一源 `brand/assets/logo/`，同步副本 `docs/assets/brand/`）

| 版本 | 文件 | 使用位置 |
|---|---|---|
| 主图形标（完整 R） | `logo-symbol.svg` | 通用图形标、报告、书籍 |
| 小尺寸图形标（简化 R） | `logo-symbol-small.svg` | 小尺寸、图标派生源 |
| 白色反色图形标 | `logo-symbol-white.svg` | 深色背景独立 R |
| 档案蓝图形标 | `logo-symbol-blue.svg` | 品牌蓝场景独立 R |
| 横版 | `logo-horizontal.svg` | 网站顶部、产品导航 |
| 竖版 | `logo-stacked.svg` | 宣传物料、启动界面 |
| 纯白反色 | `logo-white.svg` | 深色背景 |
| 单色深海军蓝 | `logo-dark.svg` | 文件、印刷、文档 |
| 档案蓝 | `logo-blue.svg` | 品牌蓝单色场景 |
| 浏览器图标 | `favicon.svg` | browser tab（深蓝圆角方 + 白色简化 R） |
| 应用图标源 | `app-icon.svg` | PWA / App 图标源（圆角方） |
| Maskable 图标源 | `app-icon-maskable.svg` | PWA maskable / Apple Touch（满版底） |
| 小尺寸反色源 | `logo-symbol-small-white.svg` / `logo-symbol-small-blue.svg` | 小尺寸 PNG 导出 |
| 资产预览图 | `logo-preview.svg` | 规范文档、验收预览 |
| 多尺寸 PNG | `png/symbol-{navy,white,blue}-{16..512}.png` | 16/24/32/48/64/128/192/512 导出 |
| 社交分享图 | `brand/assets/social/og-image.svg` | Open Graph / Twitter Card |

### 场景应用规范

| 场景 | Logo 版本 |
|---|---|
| 网站顶部 | R + uRoot 横版（`logo-horizontal.svg`，内联完整 R） |
| PWA / App | 简化 R（`app-icon.svg` / `app-icon-maskable.svg`） |
| Favicon | 小尺寸优化 R（`favicon.svg`） |
| 报告、书籍 | 完整花体 R（`logo-symbol.svg`） |
| 深色背景 | 白色反色 R（`logo-white.svg` / `logo-symbol-white.svg`） |
| 水印、印章 | 单色 R（`logo-dark.svg` / `logo-symbol.svg`） |
| 社交媒体 | 独立 R 图形标（`logo-symbol.svg` / `og-image.svg`） |

### 最小尺寸与安全留白

- 完整 R 最小使用尺寸：**64px**（低于 64px 改用简化 R）。
- 简化 R 最小使用尺寸：**16px**。
- 安全留白：图形标四周至少保留 **字形高度的 25%**（约 1/4 宽度）净空，不得与其他元素贴边。
- 圆角容器：favicon 圆角半径 14/64；App 图标 112/512。
- Maskable 安全区：核心 R 位于画布中心 80% 区域内，边缘可被系统裁切。

### 错误使用示例（禁止）

- 拉伸、压扁、倾斜或任意旋转 R 字形。
- 用普通字体 R 替代定制路径，或混用不同花体。
- 给 R 加渐变、投影、描边、3D 浮雕、金属质感或纹理背景。
- 在 R 上叠加树、叶、地球、家谱节点或徽章/皇冠/盾牌。
- 深色背景使用深色 R、浅色背景使用白色 R 导致对比不足。
- 小尺寸直接压缩完整花体 R 导致细线消失或笔画粘连。
- 修改 `docs/assets/brand/`、`apps/family-atlas/public/` 中的同步副本而不改 `brand/` 源。

文字规范：品牌名统一 `uRoot`（大小写不变）；英文描述 `GLOBAL GENEALOGY & GENETIC RESEARCH`；中文描述 `全球家族谱系与基因溯源研究平台`。产品统一称「uRoot 全球家族谱系与基因溯源研究平台」，工作台统一称「uRoot 研究工作台」，不另设独立产品名或品牌（`apps/family-atlas` 仅为技术目录名，`/atlas/` 为兼容路径）。

## 配色系统

| 语义 | Token | 色值 |
|---|---|---|
| 深海军蓝 Primary | `--ur-primary` | `#14243B` |
| 档案蓝 Interactive | `--ur-interactive` | `#3474B8` |
| 传承绿 Verified | `--ur-verified` | `#39816F` |
| 冷白背景 | `--ur-cool-white` | `#F7F9FC` |
| 卡片白 | `--ur-white` | `#FFFFFF` |
| 石板灰 | `--ur-slate` | `#667085` |
| 档案提示 | `--ur-amber` | `#C18A3C` |
| 矛盾/警示 | `--ur-conflict` | `#C94F55` |
| 待考/未知 | `--ur-unknown` | `#8793A5` |

Logo 主色为 Deep Navy `#14243B` 或纯白 `#F7F9FC`；Archive Blue `#3474B8` 作为辅助单色版本；不使用金色/古铜作为 Logo 主色。支持 Light / Dark / System。

### GPS 五级证据专属视觉

| 状态 | 颜色 | 图标 | 中文 |
|---|---|---|---|
| Proven 已证 | `#39816F` | 实心圆 + 勾 | 已证 |
| Probable 较可能 | `#3474B8` | 实心圆 + 信息符 | 较可能 |
| Possible 可能 | `#C18A3C` | 琥珀 + 问号 | 可能 |
| Unresolved 待考 | `#8793A5` | 灰 + 横线 | 待考 |
| Disproven 已否 | `#C94F55` | 红 + 叉 | 已否 |

状态不只靠颜色区分，同时提供文字标签、图标与可访问说明。

## 图标体系

统一 Lucide 风格：线宽 1.8px、圆角端点、尺寸 16/20/24/32px、颜色继承。清单见 `brand/assets/icons/` 与 `docs/brand/VISUAL_ASSET_INVENTORY.md`。禁止混用线性/拟物/彩色 Emoji/不同笔画 SVG。**功能性家族树图标、关系节点与研究流程插画不属于品牌 Logo，保持独立，不替换为 R。**

## 设计禁令

- 米黄色与复古纸张背景。
- 过多金色与古铜色。
- 过度渐变、大面积阴影、3D 图标、风格不统一的 Emoji。
- 装饰大于内容的复杂插画。
- 把测试数量等纯开发指标作为主要品牌卖点。
- 复杂的维多利亚式徽章、皇冠、盾牌、翅膀、动物纹章。
- 依赖背景纹理才能成立的 Logo。

## 响应式断点

手机 ≤640px、平板 641–1024px、桌面 ≥1025px；额外验证 320px 与宽屏。触控目标 ≥44px，正文移动端 ≥14px，重要信息 ≥16px。iOS Safe Area、系统暗色模式、Reduced Motion、键盘导航与 Focus 状态必须支持。

## 同步流程

```bash
pip install resvg-py
python3 scripts/sync-brand.py
```

该脚本从 `brand/tokens.json` 生成 `brand/design-tokens.css`、`docs/tokens.css`、`apps/family-atlas/src/tokens.css`，把 `brand/assets/logo/` 的 15 个 SVG 与社交图同步到 `docs/assets/brand/`、`apps/family-atlas/public/`，并使用 **resvg-py 从 SVG 源栅格化** PWA PNG 图标（192/512、maskable、Apple Touch）与多尺寸 PNG 导出（`brand/assets/logo/png/` 16/24/32/48/64/128/192/512 及反色/蓝色小尺寸）。同步后脚本会做 SHA-256 副本校验与 PNG 尺寸校验；若缺少 `resvg-py` 会**明确报错退出**，不会悄悄保留旧图标。新增或修改品牌资产后运行一次即可，不要手工改生成副本。
