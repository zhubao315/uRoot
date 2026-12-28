# uRoot 品牌升级实施路线图（0.0.4）

| 阶段 | 对应方案 Prompt | 0.0.4 落地状态 | 产出 |
|---|---|---|---|
| 01 品牌审计与规范 | Prompt 01 | ✅ 完成 | `BRAND_AUDIT.md`、`BRAND_POSITIONING.md`、`DESIGN_SYSTEM_SPEC.md`、`RESPONSIVE_DESIGN_SPEC.md`、`INFORMATION_ARCHITECTURE.md`、`VISUAL_ASSET_INVENTORY.md` |
| 02 Logo / VI / Tokens | Prompt 02 | ✅ 完成 | `brand/tokens.json`、`brand/design-tokens.css`、`brand/assets/logo/*.svg`、`brand/BRAND_GUIDELINES.md`、`scripts/sync-brand.py` |
| 03 PC 主站改版 | Prompt 03 | ✅ 完成 | `docs/index.html`、`docs/styles.css`、`docs/tokens.css` |
| 04 移动与平板响应式 | Prompt 04 | ✅ 完成（自动化） | 汉堡菜单、三断点、320px 保护；真机与 Playwright 视口回归待做 |
| 05 Family Atlas 统一 | Prompt 05 | ✅ 完成 | 统一 U 型 Symbol、tokens 别名、最小字号 10px；业务红线未触动 |
| 06 插画与架构/证据图 | Prompt 06 | ✅ 完成 | `hero-roots.svg`、`architecture.svg`、`gps-ladder.svg` |
| 07 内容 / SEO / 版本 | Prompt 07 | ✅ 完成 | 版本 0.0.4、SEO 元信息、`sitemap.xml`、`robots.txt`、三类用户分流 |
| 08 全平台验收与发布 | Prompt 08 | ✅ 自动化完成 / 真机待验 | `BRAND_RELEASE_AUDIT.md`、`VISUAL_REGRESSION_REPORT.md`、`ACCESSIBILITY_REPORT.md`、`RELEASE_CHECKLIST.md` |

## 后续版本（诚实保留）
- Playwright 多视口截图回归与真机验收（iPhone / iPad / Android / PC）。
- 端到端云同步、原生 App 封装。
- 统一品牌资源源文件自动同步流程已在 0.0.4 建立（`scripts/sync-brand.py`）。
