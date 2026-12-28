# uRoot 品牌视觉规范 / Brand Guidelines（0.0.4）

> 唯一品牌资源源：本目录 `brand/tokens.json`（颜色/字体/间距/证据状态）与 `brand/assets/logo/`（Logo 矢量）。
> `docs/` 与 `apps/family-atlas/` 使用由 `scripts/sync-brand.py` 同步的生成副本，禁止手工维护多套不一致的颜色与 Logo。

## 品牌定位

- **uRoot · Global Genealogy Research Platform**
- 中文：全球寻根研究与家族记忆平台
- 标语：让每一条家族线索，都有迹可循。
- 品牌核心：**Evidence · Heritage · Connection**
- 设计关键词：专业 · 可信 · 现代 · 全球化

## 品牌标识：U 型根脉

由三个几何元素构成：
1. **U**：代表 uRoot，唯一识别性。
2. **分叉根脉**：从共同根源向上生长，代表寻根、家族关系与世系传承。
3. **连接节点**：代表人物、档案、来源与证据之间的关系（传承绿表示已核验）。

不使用普通树叶、地球 Emoji 或复古卷轴代替品牌。

| 版本 | 文件 | 使用位置 |
|---|---|---|
| 主图形标 | `assets/logo/logo-symbol.svg` | 通用图形标 |
| 横版 | `assets/logo/logo-horizontal.svg` | 网站顶部、产品导航 |
| 竖版 | `assets/logo/logo-stacked.svg` | 宣传物料、启动界面 |
| 纯白反色 | `assets/logo/logo-white.svg` | 深色背景 |
| 单色 | `assets/logo/logo-dark.svg` | 文件、印刷、文档 |
| 浏览器图标 | `assets/logo/favicon.svg` | browser tab |
| 应用图标 | `assets/logo/app-icon.svg` | PWA / App 图标源 |
| 社交分享图 | `assets/social/og-image.svg` | Open Graph / Twitter Card |

文字规范：品牌名统一 `uRoot`（大小写不变）；英文描述 `GLOBAL GENEALOGY RESEARCH`；中文描述 `全球寻根研究平台`。产品统一称「uRoot 全球寻根研究平台」，工作台统一称「uRoot 研究工作台」，不另设独立产品名或品牌（`apps/family-atlas` 仅为技术目录名，`/atlas/` 为兼容路径）。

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

支持 Light / Dark / System。同一语义状态在任意页面颜色一致。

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

统一 Lucide 风格：线宽 1.8px、圆角端点、尺寸 16/20/24/32px、颜色继承。清单见 `brand/assets/icons/` 与 `docs/brand/VISUAL_ASSET_INVENTORY.md`。禁止混用线性/拟物/彩色 Emoji/不同笔画 SVG。

## 设计禁令

- 米黄色与复古纸张背景。
- 过多金色与古铜色。
- 过度渐变、大面积阴影、3D 图标、风格不统一的 Emoji。
- 装饰大于内容的复杂插画。
- 把测试数量等纯开发指标作为主要品牌卖点。

## 响应式断点

手机 ≤640px、平板 641–1024px、桌面 ≥1025px；额外验证 320px 与宽屏。触控目标 ≥44px，正文移动端 ≥14px，重要信息 ≥16px。iOS Safe Area、系统暗色模式、Reduced Motion、键盘导航与 Focus 状态必须支持。

## 同步流程

```bash
python3 scripts/sync-brand.py
```

该脚本从 `brand/tokens.json` 生成 `brand/design-tokens.css`、`docs/tokens.css`、`apps/family-atlas/src/tokens.css`，并把 Logo/Favicon 同步到 `docs/assets/brand/`、`apps/family-atlas/public/`，同时按统一 U 型标志重绘 PWA PNG 图标。新增或修改品牌资产后运行一次即可，不要手工改生成副本。
