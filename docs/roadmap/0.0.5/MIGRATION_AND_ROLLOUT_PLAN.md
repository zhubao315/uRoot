# uRoot 0.0.5 · 迁移与发布计划（Prompt 01）

> 目标：以最小风险完成命名/入口/PWA 收敛，保障既有用户数据与兼容路径零破坏。
> 分层：Prompt 01（审计，本轮）→ Prompt 02（收敛执行）→ 回归验收 → 发布 0.0.5。

## 1. 阶段划分

| 阶段 | 内容 | 风险 | 产出 |
|---|---|---|---|
| P0 · 审计（本轮完成） | 全量命名/路径盘点、能力矩阵、AI 断点、目标架构、本计划 | 无（只读） | `docs/roadmap/0.0.5/` 6 份文档 |
| P1 · 收敛执行（Prompt 02） | 用户可见名称、PWA、Title、SEO、workflow 名称、品牌源版本 | 低（纯文案/元数据） | 代码与文档改动 |
| P2 · 全量回归 | 6 校验 + pytest + Atlas typecheck/tests/build + Pages smoke | 中 | 全绿报告 |
| P3 · 发布 | 版本归一 `0.0.5`、CHANGELOG、commit、tag、Release、Pages | 中 | `v0.0.5` + 线上验收 |

## 2. P1 改动清单（按 `ROUTE_AND_NAMING_INVENTORY.md`）

1. `docs/index.html`：10 处用户可见名改为统一称谓；收敛重复 CTA；标题「一个平台，一个研究工作台」。
2. `docs/assets/architecture.svg`：第 05 层「Family Atlas 衔接」→「uRoot 研究工作台衔接」。
3. `apps/family-atlas/index.html`：`<title>`、meta description、`apple-mobile-web-app-title`。
4. `apps/family-atlas/public/manifest.webmanifest`：`name`/`short_name`/`description`；**不动 `id`/`start_url`/`scope`**。
5. `apps/family-atlas/src/main.tsx`：9+ 处用户可见文案与 aria-label。
6. `README.md` / `README_EN.md` / `apps/README.md` / `apps/family-atlas/README.md`：门面称谓统一，修正 `README_EN.md` L17 过时的「unencrypted」描述。
7. `brand/tokens.json`：`brand.chinese` 对齐「全球寻根研究平台」、`brand.version` → `0.0.5`；重跑 `scripts/sync-brand.py`。
8. `.github/workflows/pages.yml` 与 `family-atlas.yml`：step/workflow 名称统一；**保留 `_site/atlas` 路径与 smoke test 的 `atlas/` 断言**。
9. `docs/RELEASE_CHECKLIST.md`：增补「0.0.5 命名收敛检查」条目（不改历史描述）。

> 明确不改：`CHANGELOG.md` 历史条目、0.0.2–0.0.4 roadmap 与 brand 审计文档、`spec/*`、`reports/*`、`scripts/uRoot/research/*` 技术语义、`apps/family-atlas/` 目录名。

## 3. 数据兼容保障（零容忍）

| 资产 | 保障动作 |
|---|---|
| `/uRoot/atlas/` | 不重定向，Pages 仍合并 `apps/family-atlas/dist` 到 `_site/atlas` |
| PWA 身份 | `manifest.id`/`start_url`/`scope` 保持 `"./"`，已安装 PWA 不重复安装 |
| IndexedDB | 不改数据库名、版本号、对象存储与记录结构；工作区与副本不动 |
| `.uroot` 加密备份 | 不改文件头、AES-GCM/PBKDF2 参数与完整性摘要；老备份可解密 |
| Service Worker | 仅因资源变更平滑升版，不清空缓存策略、不破坏离线启动 |
| GEDCOM / Vault | 契约测试与 24 篇指南 sha256 保持不变 |

## 4. 回归验收命令

```bash
# Python 6 校验
scripts/validate-repo
scripts/validate-vault
scripts/validate-archives
scripts/validate-prompts
scripts/privacy-audit-repo
scripts/validate-research

# Python 测试
python3 -m pytest -q scripts/tests

# 品牌同步一致性
python3 scripts/sync-brand.py
python3 -m pytest -q scripts/tests/test_brand_sync.py

# Atlas 客户端
cd apps/family-atlas && npm run typecheck && npm test && npm run build

# 命名收敛检查（用户可见文件应为 0 命中）
grep -rniIl "family atlas" docs/index.html apps/family-atlas/index.html \
  apps/family-atlas/public/manifest.webmanifest apps/family-atlas/src/main.tsx \
  README.md README_EN.md apps/README.md docs/assets/architecture.svg
```

## 5. 发布步骤

1. 版本归一：`scripts/uRoot/__init__.py` `__version__ = "0.0.5"`（`SCHEMA_VERSION` 仍 `"1.0"`）；`CHANGELOG.md` 增加 `[0.0.5]` 首条。
2. 本地 commit：`release(0.0.5): converge to single uRoot brand and workbench naming`。
3. 推送到 `github.com/zhubao315/uRoot` main（如本地代理阻断，沿用 Git Data API 推送脚本）。
4. 打 `v0.0.5` tag → 触发 `release.yml`（幂等）与 `pages.yml`。
5. 验收：CI 四项 success；Release `Kit version: 0.0.5`；线上 `/uRoot/` 与 `/uRoot/atlas/` 及品牌资源 HTTP 200；PWA 安装与 `.uroot` 恢复兼容。
6. 同步远端 `/oc/uRoot`（需 sudo 权限，密码不落盘，待用户提供）。

## 6. 诚实标注（发布时保留）

- 真机（iPhone/iPad/Android/PC）与 Playwright 多视口截图回归：**待真机验证**。
- 真实 AI 调用与 Local Research Runtime：**尚未实现（0.0.6+ 规划）**。
- 本地执行为 `local_deterministic_simulation`；外部任务包需 `execution_attestation` + `needs_review`；外部盲评未执行。

## 7. 回滚预案

若 P1 后回归失败或兼容路径受损：
1. 保留 P0 基线 `9454ef6`，以 `git revert` 逐文件回退 P1 改动，不回退历史文档。
2. 若 Pages smoke test 失败，先恢复 `_site/atlas` 合并结构与 `smoke test` 断言，再定位命名改动。
3. 若 PWA 出现重复安装，检查 `manifest.id`/`start_url`/`scope` 是否被误改并立即恢复 `"./"`。
