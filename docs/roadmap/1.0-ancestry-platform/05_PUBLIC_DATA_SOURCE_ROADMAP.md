---
title: "uRoot 1.0 · 公开数据来源路线图（PUBLIC_DATA_SOURCE_ROADMAP）"
created: 2026-12-30
updated: 2026-12-30
status: audit
version: "0.1.0"
tags:
  - audit
  - roadmap
  - ancestry-platform
---

# 05 · 公开数据来源路线图（PUBLIC_DATA_SOURCE_ROADMAP）

> 定位：uRoot 1.0 路线图 Prompt 00 审计基线文档之一。基于 `data/registry/sources.yml`（29 来源）与 `licenses.yml`（A–I），提出 1.0 阶段的数据接入优先级与运营状态。
> 本文件不修改任何代码与数据。

## 1. 29 来源分层（实测）

**A. 可再发布（`open_redistributable`，6）**
GEONAMES、WIKIDATA、AADR、OPENALEX、UROOT-DERIVED-RESEARCH、UROOT-SYNTHETIC。

**B. 仅元数据（`open_metadata_only`，14）**
CBDB、HK-PRO、LOC-CHRONICLING-AMERICA、NLB-NAS-SG、OPEN-ARCHIVES、CHGIS、TGAZ、IGSR-1000G、SHARED-CM-PROJECT、CROSSREF、PUBMED、EUROPEPMC、PMC-OAI、DATACITE。

**C. API 需协议（`api_with_agreement`，2）**
SHL-OPEN-DATA（API Key + 逐数据集许可）、NARA-CATALOG（API Key + 非背书声明）。

**D. 仅链接（`link_only`，6）**
NLC-ANCIENT-BOOKS、TAIWAN-MEMORY、ARCHIVES-NZ、NAA-AU、LAC-CA、ISOGG-Y-DNA。

**E. 需许可（`permission_required`，1）**
CADAL-QIAOPI（institution_login）。

## 2. 来源运营状态定义（1.0 要求）

Prompt 02 要求为每个来源标注运营状态，枚举：

| 状态 | 含义 |
|---|---|
| `not_assessed` | 未评估 |
| `desk_checked` | 桌面核对（现状 29 来源多数为此） |
| `online_verified` | 在线核验可访问 |
| `api_tested` | API 测试通过 |
| `rights_verified` | 许可已核实 |
| `ingested` | 已接入记录级数据 |
| `blocked` | 受阻（许可/访问） |

**现状**：29 来源全部为 `desk_checked`（`last_verified: null`），无 `api_tested` / `rights_verified` / `ingested`。

## 3. 1.0 接入优先级（按价值 / 成本 / 依赖 / 风险）

| 优先级 | 来源 | 类型 | 可接入内容 | 依赖 | 风险 |
|---|---|---|---|---|---|
| P0 | **SHL-OPEN-DATA**（上海图书馆） | API Key | 家谱目录元数据、人名规范、历史地名、年号 | 需注册+逐数据集许可 | 中（授权） |
| P0 | **WIKIDATA** | CC0 | 历史人物/地名/纪年结构化 | 无 | 低 |
| P0 | **GEONAMES** | CC BY | 地名坐标/别名 | username | 低 |
| P0 | **OPENALEX / CROSSREF** | 开放元数据 | 文献书目 | 无 | 低 |
| P1 | **CBDB** | CC BY-NC-SA（单机版范围） | 历史人物 ID 关联（仅外链） | 需逐版本核验 | 中（条款） |
| P1 | **NLB-NAS-SG / HK-PRO** | 元数据 | 海外华人档案目录 | 无 | 中（条款） |
| P1 | **CHGIS / TGAZ** | 元数据 | 历史地名/行政边界 | 无 | 低 |
| P1 | **ISOGG-Y-DNA** | Link Only | Y 树参考（外链） | 无 | 中（科学表述） |
| P2 | **NARA-CATALOG** | API Key | 华人移民/排华档案 | 需注册+非背书声明 | 高（隐私/授权） |
| P2 | **CADAL-QIAOPI** | 机构登录 | 侨批全文 | 需机构许可 | 高（授权） |
| P3 | **NLC-ANCIENT-BOOKS / TAIWAN-MEMORY** | Link Only | 古籍/记忆库 | 无 | 高（授权） |

## 4. 接入操作步骤（合规基线）

1. 在 `data/registry/sources.yml` 记录来源元数据与许可。
2. `data/catalog/datasets.yml` 建 Dataset Manifest，`permission_status` 与 `redistribution_status` 如实填写。
3. 运行 `scripts/data-registry-validate` 与 `scripts/data-audit`。
4. 仅对 `public_allowed` 的 Manifest 写入 `data/public/`（`data-audit` 守卫）。
5. `scripts/site-index-build` 重建静态索引并更新 `research-stats.json`。
6. 若涉及 API Key：仅从环境变量读取，**不落盘**，CI 不批量抓取。

## 5. 2026 年可落地的「真实记录 > 0」路径

- 短期（不改 `real_external_dataset_records=0` 的诚实口径除非真的接入）：
  - 先接入 **WIKIDATA / OPENALEX / CROSSREF / GEONAMES** 的公开元数据（无需密钥），使 `real_external_dataset_records > 0` 可核验。
  - SHL / NARA 需 API Key，走 `api_with_agreement` 人工授权。
- 长期：逐数据集 `rights_verified` 后接入，`ingested` 计数。

## 诚实边界

- 本文全部基于 `data/registry/sources.yml` 现有 29 条记录，未新增或虚构任何来源。
- 接入优先级为**规划**，未实际调用任何 API；`real_external_dataset_records = 0` 仍为当前真实值。
- 网址与许可条款以来源官网最新为准；不把 `desk_checked` 写成 `rights_verified`。
- 公开资料与私人研究数据彻底分离；原始基因型与在世者信息永不入库/公开。
