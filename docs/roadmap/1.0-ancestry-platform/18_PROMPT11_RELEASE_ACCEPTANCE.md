---
title: "uRoot 1.0 · Prompt 11 验收报告（SEO 与内容发现）"
created: 2026-12-31
updated: 2026-12-31
status: acceptance
version: "0.1.0"
tags:
  - roadmap
  - ancestry-platform
  - prompt-11
---

# 18 · Prompt 11 验收报告 · SEO 与内容发现（1.0）

> 定位：uRoot 1.0 阶段 D 发现与增长组交付的验收记录。状态使用严格枚举 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`。
> 验收依据：本仓库真实文件、实跑命令与测试输出。范围依据 `07_IMPLEMENTATION_PHASES.md` 阶段 D「结构化数据 / sitemap / 站内搜索」。

## 1. 交付物清单

| 类别 | 文件 | 说明 |
|---|---|---|
| SEO 确定性生成器 | `scripts/uRoot/data_hub/seo.py` | 从真实 `docs/*.html` 的 `<title>`/`meta description`/`canonical`/`<h1>`、`research-stats.json`、`research-index.json` 确定性复算：schema.org `@graph` JSON-LD（Organization / WebSite + SearchAction / WebPage / CollectionPage / BreadcrumbList）、sitemap、robots、站内搜索发现数据；强制 `FORBIDDEN_KEYS`（`aggregateRating`/`review`/`offers`/`price`/`foundingDate`/`email`/`telephone`/`address`/`numberOfItems`）与三条概念边界；幂等标记块注入 |
| 校验入口 | `scripts/seo-build`（含 `--check`） | 生成并幂等校验全部 SEO 产物；加入 `.github/workflows/validate.yml` 成为第 13 项 CI 校验 |
| 结构化数据资产 | `docs/data/seo-structured-data.json` | 单一数据源：站点级 `@graph` + 9 个页面（8 静态 HTML + `/atlas/`）各自 `@graph`、概念边界、诚实说明与禁用键清单 |
| 页面注入 | `docs/*.html`（8 页） | 每页 `</head>` 前以 `<!-- uRoot:seo-jsonld:begin/end -->` 包裹 `<script type="application/ld+json">`，严格保持各页行尾（`index.html` CRLF，其余 LF） |
| 站点地图与 robots | `docs/sitemap.xml`、`docs/robots.txt` | sitemap 覆盖 9 个真实页面 URL + 7 个首页真实锚点（16 条），含 `<lastmod>`（取真实快照日期 `counted_at`）；robots 指向 sitemap |
| 站内搜索发现 | `docs/data/search-discovery.json`、`docs/research-center.html`、`docs/library.js`、`docs/library.css` | 从真实索引一对一派生 12 条检索建议（`query`/`category`/`item_id`）与 6 个内容域入口计数；新增「快速发现」区；支持 `?q=` 深链以兑现 SearchAction；顶栏/页脚未改，品牌守卫不回归 |
| 测试 | `scripts/tests/test_prompt11_seo.py` | 7 项：产物幂等、结构化数据覆盖真实页、无虚构/隐私字段、sitemap 与 robots 完整性与诚实 lastmod、SearchAction 与建议词真实溯源、前端深链/发现与品牌对齐、CI 与诚实说明 |

## 2. 验收矩阵（Prompt 11）

| 编号 | 验收项 | 状态 | 依据 |
|---|---|---|---|
| 11-1 | schema.org 结构化数据覆盖全部真实公开页面 | PASS | 8 个 `docs/*.html` + `/atlas/` 共 9 页，每页可解析 JSON-LD `@graph`，`description` 与页面 `meta description` 完全一致 |
| 11-2 | 结构化数据诚实无虚构 | PASS | `_assert_honest` 拒绝 `FORBIDDEN_KEYS`；无 `Person`、个人 DNA、聚合评分、报价、虚构联系方式；三条概念边界随数据发布 |
| 11-3 | sitemap 覆盖真实页面与真实锚点、XML 合法 | PASS | 16 条唯一 `<loc>`，9 页面 URL + 7 首页锚点均来自真实 `id`；`ET.fromstring` 校验通过；`robots.txt` 指向 sitemap |
| 11-4 | `lastmod` 诚实标注口径 | PASS | 全部取 `research-stats.json` 的真实快照日期 `counted_at`（2026-12-30），并在 `honesty_notes` 声明非逐页面精确编辑时间 |
| 11-5 | 站内搜索可发现性与 SearchAction 深链可用 | PASS | `SearchAction` 指向 `research-center.html?q={search_term_string}`；`library.js` 解析 `URLSearchParams` 的 `q` 并填入搜索框；12 条建议词与 6 内容域入口全部一对一派生自真实索引 |
| 11-6 | 品牌守卫与索引统计不回归 | PASS | `test_brand_sync.py` PASS；`indexed_items=323`、`real_external_dataset_records=0`；11 项既有校验无回归 |
| 11-7 | CI 校验链纳入 SEO 幂等校验 | PASS | `.github/workflows/validate.yml` 新增 `scripts/seo-build --check`（13 项） |

## 3. 实跑记录（2026-12-31）

| 检查 | 结果 |
|---|---|
| `scripts/seo-build` + `--check` | PASS（pages=9, sitemap_urls=16, suggestions=12, content_domains=6, written=0, real_external_records=0） |
| 13 项校验链（`validate-repo` / `validate-vault` / `validate-archives` / `validate-prompts` / `privacy-audit-repo` / `validate-research` / `validate-dna` / `data-registry-validate` / `data-audit` / `source-operations-report` / `data-center-readiness` / `site-index-build --check` / `seo-build --check`） | 全 PASS（privacy scanned_files=906 denylist_terms=0；validate-dna evals=12/12；validate-repo links_checked=807 errors=0；items=323） |
| `pytest test_prompt11_seo.py` | PASS（7 passed） |
| `pytest test_brand_sync.py + test_prompt10_data_center.py + test_site_index.py + test_prompt09_services.py` | PASS（30 passed） |
| 前端 `tsc --noEmit` / `tsx --test src/*.test.ts` / `vite build` | PASS（51 passed）；`node --check docs/library.js` PASS |

## 4. 诚实边界与待验证

- **结构化数据不越界**：仅声明真实存在的页面、组织与站内搜索入口；不发布 `Dataset` 下载分发、不宣称 `numberOfItems` 为真实外部记录、不含个人 DNA 或真人世系；`real_external_dataset_records` 保持 0。
- **站内搜索纯本地**：`SearchAction` 指向浏览器本地检索页，无后端、无服务器 API Key；建议词一对一派生自 `research-index.json` 真实条目，不编造词条或虚构统计。
- **lastmod 口径**：以数据快照日期代替逐页面精确编辑时间，已在 `honesty_notes` 明示，避免伪造新鲜度。
- **未验证**：真实搜索引擎收录、Rich Results 展示与外部爬虫抓取须上线后由搜索引擎验证；本组不伪造任何线上 SEO 指标。
- **未推送远端**：本次 commit 仅本地提交，未 push；待用户指示后统一推送。

## 5. 下一步

- Prompt 12：数据质量、安全与生产验收（届时更新 `08_ACCEPTANCE_MATRIX.md` 的 1.0 基线项，含当前 `items=323`）。
