---
title: "uRoot 1.0 · 隐私与版权计划（PRIVACY_AND_RIGHTS_PLAN）"
created: 2026-12-30
updated: 2026-12-30
status: audit
version: "0.1.0"
tags:
  - audit
  - roadmap
  - ancestry-platform
---

# 06 · 隐私与版权计划（PRIVACY_AND_RIGHTS_PLAN）

> 定位：uRoot 1.0 路线图 Prompt 00 审计基线文档之一。汇总 0.1.0 既有隐私/许可治理，并给出 1.0 新增内容域的强制红线与操作流程。
> 本文件不修改任何代码与数据。

## 1. 既有治理（0.1.0，不削弱）

- **许可分级 A–I**（`data/registry/licenses.yml`）：`repo_code_license = MIT`、`repo_code_license_covers_third_party_data = false`、`unknown_license_policy = index_only_no_ingest`。
- **运营策略**（`update-policy.yml`）：`ci_default_fetch = false`、`bulk_mirror_allowed = false`、`raw_genotype_policy`、`living_person_policy`、`api_key_management`。
- **数据目录守卫**：`data/public/` 每个文件必须有 `public_allowed` 的 Dataset Manifest 支撑（`data-audit` 守卫，CI 执行）。
- **隐私审计**：`scripts/privacy-audit-repo`（PII 规则 + fixtures 虚构标记）+ `scripts/validate-vault`。
- **DNA 隐私**：AES-256-GCM + PBKDF2（310,000 次），云端 AI 默认关闭仅显式 opt-in，禁止医疗/疾病/保险/执法用途，原始基因型永不入库。
- **公开/私有隔离**：公开资料不能因与某私人家谱相关就自动进入公开网站；公开实体永不自动写入私人 Vault。

## 2. 1.0 新增内容域的隐私红线

### 2.1 姓氏百科（Prompt 03）
- `SurnameProfile` **不含任何在世者**；仅姓氏层面的源流学说与历史地理。
- `SurnameOriginClaim` 必须带 `caveat: "同姓≠同宗"`，不指向具体家族世系。
- 不得把某姓氏与某位真实个人的基因公司祖源结果混为同一事实。

### 2.2 宗族 / 堂号 / 郡望 / 字辈（Prompt 04）
- 只收已公开出版的族谱/地方志信息，或用户授权内容；**不得采集活人族谱**。
- 郡望/堂号是文化标签，不写作血缘事实；字辈按序列展示可含生僻字，但不含在世者姓名。
- 涉及宗族领袖/成员的现代姓名须 `living_status` 过滤，默认私有。

### 2.3 家谱目录 / 版本（Prompt 05）
- 只登记**馆藏目录级**信息（题名/藏所/版本/卷册），**不发布谱页影像**除非 `rights_verified`。
- `digitization_status` / `rights_status` 必填，`link_only` 来源只给外链。
- `EvidenceFragment`（页码级）须带 `artifact_sha256`、`page_id`、`rights_status`、`review_status`。

### 2.4 Y-DNA 树（Prompt 06）
- 只展示**群体遗传学**层面的单倍群树与参考人群，**不展示任何个人 DNA 结果**。
- 强制 `caveat: "群体遗传≠个人家系"`；不输出家系血缘结论。
- 参考数据仅 `metadata_only` 或 `open_redistributable`（AADR 元数据、ISOGG 外链）。

### 2.5 迁徙与历史地名（Prompt 07）
- 地名考据只引用公开史料与 `data/places/historical-places.yml` 既有条目；不编造坐标/沿革。
- 现代行政区划与历史地名并列时标注年代口径。

### 2.6 祖源服务（Prompt 09）
- 服务承诺不越界（不保证找到祖先），不收集身份证件号、住址等敏感信息。
- 用户提交材料默认私有，公开前须显式授权。

## 3. 版权与署名规则（1.0 强制）

| 规则 | 执行 |
|---|---|
| 任何外部内容必须可追溯到 `source_id` | `source_refs` 必填，`sources.yml` 登记 |
| `unknown_license_policy = index_only_no_ingest` | 授权未知只建索引，禁下载/镜像/发布 |
| 署名（credentials/attribution） | `licenses.yml` A–I 分级要求 |
| 商业/再分发限制 | 遵循来源 `restricted_operations` |
| 页码级引用 | 用 `EvidenceFragment`，保留 `artifact_sha256` 与 `page_id` |

## 4. 隐私 / 版权验收清单（Prompt 12 使用）

- [ ] 新增公开实体 schema 均含 `rights_status` 与 `verification_status`。
- [ ] `data/public/` 无无 Manifest 的文件（`data-audit` PASS）。
- [ ] `privacy-audit-repo` 无新增 PII 告警。
- [ ] 所有姓源/宗族/家谱/迁徙内容页均含三条概念边界声明。
- [ ] 无任何原始基因型文件、无在世者个人标识、无受限谱页影像。
- [ ] 新增来源均如实标注 `status` 与 `last_verified`，未核验不写 `rights_verified`。

## 诚实边界

- 本文为**计划**；所有红线基于 0.1.0 既有规则（`licenses.yml`、`update-policy.yml`、`privacy-audit-repo`）扩展，未修改任何现有策略文件。
- 不编造任何真实来源、许可条款或隐私案例。
- 公开资料与私人研究数据彻底分离；`SurnameProfile` 等公开实体永不自动写入私人 Vault。
