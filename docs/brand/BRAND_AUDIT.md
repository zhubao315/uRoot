# uRoot 品牌视觉审计（0.0.4 改版前）

> 审计基准：GitHub main 分支 `4e3f30a`（0.0.3），线上主站与 Family Atlas 源码。纯审计记录，不含真实个人资料。

## 1. 定位偏差
- 首页标题与文案停留在「全球寻根研究工具箱」，而产品已发展为 Global Genealogy Research Platform（全球档案研究、中文及海外华人指南、Obsidian 知识库、GEDCOM 互操作、AI 多角色研究引擎、GPS 证据治理、Family Atlas 多端 PWA、家族数字记忆）。

## 2. 两套设计系统并存
| 维度 | 主站（0.0.3 前） | Family Atlas（0.0.2 起） |
|---|---|---|
| 背景 | 纸色 `#F7F4EC` | Cool White `#F7F9FC` |
| 主色 | 旧藏蓝 `#1B2A44` | Deep Navy `#14243B` |
| 强调 | 旧蓝 `#2E5AA8`、古铜 `#8B7D5A` | Archive Blue `#3474B8`、Heritage Green `#39816F` |
| 标题 | 衬线 Songti/Noto Serif | 无衬线 Noto Sans SC |

结论：主站偏复古档案馆，Family Atlas 偏现代数字档案，缺乏统一品牌识别。

## 3. Logo 三处不统一
- 主站顶栏自绘根系节点 SVG；
- Hero 为根系+经纬线+文献插画；
- Family Atlas 使用通用树形图标 + 旧金色 `#e7d8b6` 底色。

## 4. 图标与字号
- 主站局部自绘 SVG 与 Atlas 自绘 Icon 组件笔画/圆角不统一；
- Atlas 存在大量 7–10px 小字号，密度过高影响可读性。

## 5. 信息架构与指标
- 六个数字指标混合「45 档案指南 / 21 提示词 / 8 角色 / 6 层 / 77 自动化测试 / 0 自动合并」，其中测试数量属纯开发指标，不宜作为品牌卖点；
- 快速开始直接展示 Python 命令，未按用户类型分流。

## 6. 移动端导航
- 920px 隐藏导航、760px 又改为横向滚动，761–920px 区间导航消失或不可达，未形成明确汉堡菜单交互。

## 7. 版本与信息过期
- `docs/index.html`、`docs/assets/hero-roots.svg` 仍显示 `0.0.2`，而 CHANGELOG 已到 `0.0.3`；
- Family Atlas 介绍未体现 0.0.3 的证据台账、GEDCOM 保真审计与树形手势缩放。

## 8. 改版决策（0.0.4）
1. 建立唯一品牌资产源 `brand/tokens.json` + `brand/assets/logo/`，由 `scripts/sync-brand.py` 同步到主站与 Atlas。
2. 统一 U 型根脉标志与 Deep Navy / Cool White / Archive Blue / Heritage Green 体系。
3. 按「首屏 → 产品入口 → 研究流程 → 核心能力 → 全球档案 → GPS 证据 → AI 引擎 → 三类快速开始 → 隐私边界 → 文档入口」重构首页。
4. 移动端汉堡菜单 + 三断点（≤640 / 641–1024 / ≥1025）+ 320px 保护。
5. Atlas 接入统一 Symbol 与 tokens，最小字号提升至 10px。
6. 补齐 SEO（Title/Description/OG/Twitter/Canonical/sitemap/robots）与版本统一 0.0.4。
