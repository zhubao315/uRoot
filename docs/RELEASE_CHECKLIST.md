# uRoot 发布检查清单 / Release Checklist

固化 `0.0.2` 及后续版本的发布流程，避免版本缓存与 CI 依赖不一致。

## 发布前

1. **版本归一**：确认 `scripts/uRoot/__init__.py` 的 `__version__`、`CHANGELOG.md` 首版条目、README badge 与仓库名一致；`SCHEMA_VERSION` 与产品版本解耦。
2. **依赖齐备**：`requirements.txt`、`.github/workflows/validate.yml`、`.github/workflows/release.yml` 均含 `pyyaml pytest pillow cryptography`（`validate.yml` 另含 `resvg-py`），与 `test_docintel.py` / `pdf_report` / 品牌同步 / DNA 加密的实际需求一致。
3. **全量校验**：
   ```bash
   scripts/validate-repo
   scripts/validate-vault
   scripts/validate-archives
   scripts/validate-prompts
   scripts/privacy-audit-repo
   scripts/validate-research
   scripts/validate-dna
   scripts/data-registry-validate
   scripts/data-audit
   scripts/site-index-build --check
   python3 -m pytest -q scripts/tests
   ```
   预期 0 errors；`quality-report.md` 的 2 条 `living_status unknown` 警告属预期提示。0.0.8 起 `data-registry-validate` 强制 `data/public/` 每个文件有 `public_allowed` Manifest 支撑，授权未知数据禁止进入公开目录；0.1.0 起 `site-index-build --check` 校验静态研究索引与真实统计与生成器一致。
   Atlas：`cd apps/family-atlas && npm run build`（typecheck + 46 tests + vite build）。
4. **隐私复检**：确认私有真实姓名、地点、档案号、在世者信息 0 命中；`examples/` 与 `fixtures/` 全为纯虚构并带合成标记。
5. **落地页**：`docs/index.html`、`docs/research-center.html`、`docs/library.css`、`docs/library.js`、`docs/data/research-index.json`、`docs/data/research-stats.json`、`docs/styles.css`、`docs/assets/*.svg` 链接有效，配图为纯虚构合成矢量插画，不含真实个人资料；`pages.yml` smoke test 校验主页、公开资源中心与 `/atlas/` 工作台。
6. **命名收敛（0.0.5 起）**：用户可见文件（`docs/index.html`、`apps/family-atlas/index.html`、`apps/family-atlas/public/manifest.webmanifest`、`apps/family-atlas/src/main.tsx`、`README.md`、`README_EN.md`、`apps/README.md`、`docs/assets/architecture.svg`）不再出现独立产品名 `Family Atlas`；工作台统一称「uRoot 研究工作台」；`/atlas/` 兼容路径、`manifest.id/start_url/scope`、IndexedDB、`.uroot` 备份与 Service Worker 均未被破坏。

## 发布

1. `git push -u origin main` → 触发 `validate.yml`。
2. `git tag vX.Y.Z && git push origin vX.Y.Z` → 触发 `release.yml`，重新生成 `quality-report.md` 并创建 GitHub Release。
3. GitHub Pages（0.0.2 起为 GitHub Actions 模式）：仓库 Settings → Pages → Source 选 **GitHub Actions**（一次性手动配置）；`.github/workflows/pages.yml` 构建 `docs/` + `apps/family-atlas/dist` 合并为统一站点并 smoke test，验证主页 <https://zhubao315.github.io/uRoot/> 与工作台 <https://zhubao315.github.io/uRoot/atlas/> 可访问。

## 发布后

- 核对 Release 附件中的 `quality-report.md` 版本号与 `__version__` 一致。
- 核对 landing page 主视觉、架构图、GPS 阶梯图加载正常。
