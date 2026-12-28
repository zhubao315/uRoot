# uRoot 0.0.5 · 目标架构（Prompt 01）

> 定位：**收敛后的单一平台架构**，不重写引擎、不替换数据模型、不新增运行时通道。
> 一句话：一个品牌 `uRoot`、一个产品 `uRoot 全球寻根研究平台`、一个工作台 `uRoot 研究工作台`，底层仍是 Markdown/YAML 正式库 + Python 研究引擎 + 浏览器只读工作台。

## 1. 目标信息架构

```text
uRoot · 全球寻根研究平台（唯一品牌 / 唯一产品）
│
├─ 主站 docs/index.html（/uRoot/）
│   └─ 定位、能力、流程、档案地图、GPS 证据、六层引擎、身份分流、诚实边界
│
├─ uRoot 研究工作台（/uRoot/atlas/，兼容路径保留）
│   └─ 浏览器 PWA：GEDCOM / Vault / ZIP 只读导入、家族树、人物档案、
│      时间线、来源、迁徙记录、家族故事、IndexedDB 多工作区、AES-GCM 加密备份
│
├─ 正式数据层（唯一事实来源）
│   └─ Markdown / YAML Vault（14 类实体、稳定 ID、GPS 证据评级）
│      + 24 篇保留档案指南 + 21 篇华人指南 + 45 篇总计
│      + 21 提示词 / 21 复核卡 / 4 模板
│
├─ Python 研究引擎（scripts/uRoot/research/）
│   └─ 六层架构 · 8 模型无关角色 · GPS · 来源独立性 · Case/断点恢复 ·
│      Proposed Patch 人工审批 · 红队 · 中文文献 · Heritage · 外部任务包
│
└─ 品牌与发布基础设施（不随产品改名变动）
    ├─ brand/tokens.json（唯一品牌源）→ scripts/sync-brand.py → docs/ + apps/
    └─ .github/workflows/（validate / release / pages / workbench-ci）
```

## 2. 单一品牌/命名契约

| 层级 | 唯一名称 | 兼容/历史 |
|---|---|---|
| 品牌 | `uRoot` | 英文副名 `GLOBAL GENEALOGY RESEARCH` |
| 产品 | `uRoot 全球寻根研究平台` | 英文 `uRoot · Global Genealogy Research Platform` |
| 工作台 | `uRoot 研究工作台` | 路径 `/uRoot/atlas/` 保留，不重定向 |
| 页面 Title | `uRoot · 全球寻根研究平台` | 工作台页与主站一致，不再出现 Family Atlas |
| PWA | `name: uRoot · 全球寻根研究平台` / `short_name: uRoot` | `id`/`start_url`/`scope` = `"./"` 不变 |

## 3. 与 0.0.4 的差异（最小变更面）

| 维度 | 0.0.4 | 0.0.5 目标 |
|---|---|---|
| 用户可见产品名 | `Family Atlas` 独立展示 | 全部收敛为 `uRoot 研究工作台` |
| 主页入口 | 4+ 处重复 CTA | 单一主入口 + 能力门户 |
| PWA 名称 | Family Atlas | uRoot |
| `/atlas/` 路径 | 兼容 | **不变（保留）** |
| 技术目录 `apps/family-atlas` | 原名 | **0.0.5 保留，不迁移** |
| 引擎与数据层 | 稳定 | **不变** |
| 真实 AI 调用 | 无 | **仍无（0.0.6+）** |

## 4. 保持不变的核心资产（保护清单）

1. `/uRoot/atlas/` 兼容路径与 Pages 合并 `_site/atlas`。
2. `manifest.webmanifest` 的 `id`/`start_url`/`scope`、图标与 shortcuts。
3. IndexedDB 数据库与对象存储、工作区记录、`local-store.ts` / `workspaces.ts`。
4. `.uroot` 加密备份（AES-GCM + PBKDF2）与 `crypto.ts` / `vault-zip.ts`。
5. Service Worker `sw.js` 缓存与更新策略。
6. GEDCOM Python↔TS 契约测试、24 篇保留指南 sha256、6 校验。
7. `brand/tokens.json` 单源同步链路。

## 5. 面向未来的扩展位（0.0.6+，本版本不实现）

```text
[预留] 模型适配器层（OpenAI 兼容 / 本地 Ollama / 自定义）
   ↑ 仅通过外部任务包或后续 adapter 接入，绝不绕过人工审批与 GPS 评级
[预留] Local Research Runtime
[预留] 多模态档案与混合检索
[预留] 证据知识图谱
[预留] AI 治理与评测
```

设计原则：**扩展位只在引擎侧与任务包边界增加，不改变「正式 Vault 唯一事实来源 + 人工审批写回」的安全模型**；工作台在未来可作为只读/受控视图，不承担绕过审核的写权限。

## 6. 架构验收标准

- `grep -rniIl "family atlas"` 在用户可见文件（`docs/index.html`、`apps/family-atlas/index.html`、`manifest.webmanifest`、`src/main.tsx`、`README*.md`、`apps/README.md`、`docs/assets/architecture.svg`）结果为 **0**；历史与兼容路径例外单独列明。
- 6 校验 PASS、Python pytest 全绿、Atlas typecheck + tests + build 全绿、Pages smoke test 通过。
- `/uRoot/` 与 `/uRoot/atlas/` 均 HTTP 200，PWA 可安装、离线启动、`.uroot` 加密备份可解密恢复。
- 线上与 README 表述明确区分「确定性模拟 / 外部任务包 / 尚未实现的真实 AI」。
