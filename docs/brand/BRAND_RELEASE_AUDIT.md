# uRoot 0.0.4 品牌发布审计 / Brand Release Audit

> 区分「通过」「失败」「待修复」「待真机验证」。本审计基于源码与自动化检查，未做真实设备截图。

## 品牌一致性 — 通过
- Logo：唯一 U 型根脉源 `brand/assets/logo/logo-symbol.svg`，主站与 Atlas 均引用统一图形与色彩，已消除三处不统一。
- 色彩：唯一源 `brand/tokens.json` → `scripts/sync-brand.py` → `docs/tokens.css` 与 `apps/family-atlas/src/tokens.css`；Atlas 内部变量绑定 `--ur-*` 别名。
- GPS 五级证据：主站图例、证据阶梯图、Atlas 共用同一五级色 + 图标 + 文字。
- 深浅色：Atlas 支持 Light/Dark/System，主站遵循系统 `color-scheme`。
- 版本号：首页、Hero、产品入口、页脚与 `hero-roots.svg` 统一为 0.0.4。

## 响应式 — 自动化通过 / 真机待验
- 三断点（≤640 / 641–1024 / ≥1025）、320px 保护、汉堡菜单、触控目标 ≥44px 已在 CSS 实现。
- **待真机验证**：iPhone Safari、iPad Safari 横竖屏、Android Chrome、Android 平板、PC Chrome/Edge/Safari 的实际渲染与多点触控。

## 技术质量 — 通过
- Python 6 校验全 PASS；`pytest` 全绿（94 passed）。
- Atlas：TypeScript typecheck + 27 tests + Vite build 全绿。
- GEDCOM 合约测试、隐私审计（PII 0 命中）通过。
- Pages 部署后 smoke test 覆盖品牌资产、tokens、sitemap、robots 与版本标记。

## 业务红线 — 通过
- 未重写 GEDCOM 解析器、未改 Vault Schema、未改研究引擎校验逻辑。
- 未自动合并人物、未允许 AI 写入未经审批的正式库。
- 全部示例与插画为纯虚构，不含真实个人资料。

## 失败 / 待修复
- 无已知自动化失败项。

## 待真机验证清单
见 `RESPONSIVE_TEST_REPORT.md` 与 `VISUAL_REGRESSION_REPORT.md`。
