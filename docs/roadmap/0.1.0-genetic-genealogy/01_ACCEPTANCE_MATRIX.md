# 0.0.7 验收矩阵

> 每项标明验证方式、实际结果；未跑过的一律「待验证」，不写「通过」。

| # | 验收项 | 期望 | 方式 | 结果 |
|---|---|---|---|---|
| 01 | `__version__` 与 CHANGELOG 首版一致 | 0.0.7 | `scripts/validate-research` | PASS (version=0.0.7, roles=8, schemas=4) |
| 02 | 角色目录 8 个、DNA 能力/禁止动作齐备 | 8 角色 | `scripts/validate-research` | PASS |
| 03 | DNA 9 个 JSON Schema | 9 | `scripts/validate-dna` | PASS (schemas=9) |
| 04 | 12 个纯虚构 DNA Evals | 12/12 | `scripts/validate-dna` | PASS (evals=12/12) |
| 05 | 仓库链接/档案/提示词校验 | errors=0 | `scripts/validate-repo` | PASS (archives=45 prompts=21 links_checked=736 warnings=2) |
| 06 | 隐私审计 | denylist_terms=0 | `scripts/privacy-audit-repo` | PASS |
| 07 | DNA 研究测试 | 全绿 | `pytest scripts/tests/test_dna_research.py` | PASS (22 passed) |
| 08 | Python 全量回归 | 全绿 | `pytest scripts/tests`（除 E2E）+ `pytest scripts/tests/test_e2e_families.py` | 124 passed（除 E2E）+ E2E 2 passed = 126 passed |
| 09 | 工作台构建 | typecheck + 测试 + vite build | `npm run build` | PASS (42 tests passed) |
| 10 | 品牌同步与 R 字形一致 | 全绿 | `pytest scripts/tests/test_brand_sync.py` | PASS |
| 11 | 首次使用不加载虚构样例 | 空数据不显示虚构统计 | `overview.tsx` 代码审查 | Implemented（初始 `parseGedcom('')` / `emptyDnaDataset()`） |
| 12 | 5 种引导选择 | 创建项目/导入 GEDCOM/导入 Vault/导入 DNA 匹配/纯虚构演示 | `overview.tsx` | Implemented |
| 13 | 统一导航 9 项 | 9 | `main.tsx::views` | Implemented |
| 14 | DNA 9 个二级页 | 9 | `dna-view.tsx::DNA_SUBPAGES` | Implemented |
| 15 | 全局搜索 | 人物/DNA 匹配/档案/证据/地名 | `evidence.ts::searchAll` + `main.tsx` | Implemented（TS 单元测试覆盖） |
| 16 | 正文关键控件字号 ≥11px | ≥11px | `styles.css` / `modules.css` | Implemented（原 76 处 10px 已提升到 11px） |
| 17 | 移动端底部导航 + 抽屉 | 5 项底部导航 + 抽屉 | `main.tsx::BOTTOM_NAV` + `modules.css` | Implemented（代码层；真机待验证） |
| 18 | DNA 加密（无口令不落未加密 IndexedDB） | AES-256-GCM + PBKDF2 | Python + TS 测试 | Implemented（单测覆盖） |
| 19 | 云端 AI opt-in 仅发送脱敏聚合摘要 | 未授权抛错、禁原始基因型键 | `test_dna_research.py` / `dna.test.ts` | Implemented |
| 20 | 真实 AI Provider 网关调用 | Tool Calling / 结构化输出 | — | Not Implemented（待验证） |
| 21 | 外部在线查档与盲评 | 真实成绩 | — | Not Implemented（诚实边界） |
| 22 | 大规模性能基准 | 10,000 人物 / 100,000 匹配 | — | Not Implemented（待验证） |
| 23 | 真机与 Playwright 多视口回归 | 1440/1024/768/390 | — | 待验证 |
| 24 | 线上 Pages smoke test | 版本 0.0.7 + 品牌资产 | `pages.yml` + curl | PASS（远端 main `622021c25f3f`，tag/Release `v0.0.7` `Kit version: 0.0.7`，CI validate / Workbench CI / release / Deploy Pages 全 success；主页、`/atlas/`、R 资产、截图、manifest、bundle 全 HTTP 200） |

## 视觉回归状态

- 本地无头 Chrome（CDP）截图：已生成并人工核对 7 张（`docs/brand/screenshots/007-*.png`，1440×900 与 390×844，覆盖落地页、首次引导、研究总览有数据态、DNA 工作区、证据核验中心）。
- 真机（iPhone / iPad / Android / PC）：**待真机验证**。
- Playwright 自动化回归：**待验证**。
