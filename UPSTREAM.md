# 上游来源与保留策略 / UPSTREAM

## 上游项目

- 仓库：`mattprusak/autoresearch-genealogy`
- 地址：https://github.com/mattprusak/autoresearch-genealogy
- 引入时 HEAD：`33da6f18e1458fb27d92d2e3ea9c53a14642cb75`
- 引入日期：2026-12-24
- 上游许可：MIT（`LICENSE` 逐字节保留，SHA-256 `3fdc90d2fa46e6412b9e612fb7ada2e1365882570d12747b82a26fb5c1e5af79`）

本仓库以克隆方式保留上游 git 历史，随后只保留下列上游文件，其余上游文件已由 `huaren-roots` 的新结构、数据、脚本与文档替换：

## 逐字节保留的上游文件（25 个）

1. **24 篇上游档案指南**：路径与内容完全不变，清单与 SHA-256 见 [spec/upstream_archives_sha256.txt](spec/upstream_archives_sha256.txt)。包括：
   - 欧洲 14 篇：`ireland.md`、`england-wales.md`、`scotland.md`、`france.md`、`italy.md`、`spain-portugal.md`、`germany.md`、`netherlands.md`、`austria.md`、`hungary.md`、`norway.md`、`sweden.md`、`poland.md`、`russia-ukraine.md`
   - 美洲 8 篇：`usa-colonial.md`、`usa-immigration.md`、`usa-census.md`、`usa-vital-records.md`、`usa-military.md`、`african-american.md`、`canada.md`、`mexico-latin-america.md`
   - 大洋洲与跨国 2 篇：`australia-nz.md`、`jewish-genealogy.md`
2. **`LICENSE`**：上游 MIT 许可原文，未作任何修改。

> `archives/README.md` 原为上游文件，现已重写为国际 + 华人 + 海外华人三入口索引；它不是 24 篇保留指南之一，不在哈希清单中。`archives/` 根目录 24 篇上游指南的路径、字节与哈希均不变。

## 为什么保留这些指南

24 篇上游指南覆盖欧洲、美洲、大洋洲与跨国的常规族谱档案，是华人寻根研究“侨居地/中转地”一端的重要基础。它们的原始核验日期、链接与口径属于上游作者；本仓库不对其内容作任何修改，也不对其时效性作重新保证。若上游链接失效，请以上游原文与机构官网为准，并在研究日志中记录。

## 新增内容与上游的关系

- **21 篇新增档案指南**：`archives/chinese/`（mainland 6、hong-kong 1、macau 1、taiwan 1）与 `archives/diaspora/`（12），以及重写的 `archives/README.md`。
- **数据模型、模板、提示词、复核卡、工作流、参考文档、脚本与测试**：均为 `huaren-roots` 新增或重写，不来自上游。
- 上游其余文件（原 README、原 Rubik/Ruby 脚本、原有 prompts/spec 等）未保留，相关功能由新实现替代。

## 上游同步策略

1. `upstream` 远程保留为 `https://github.com/mattprusak/autoresearch-genealogy.git`；`origin` 为 `https://github.com/zhubao315/huaren-roots.git`。
2. 同步前先 `git fetch upstream` 并比较 24 篇保留指南的 SHA-256 与 `spec/upstream_archives_sha256.txt`。
3. **默认不改写 24 篇上游指南**。若上游更新了这些文件，由维护者单独审查后：
   - 在 PR 中逐篇说明改了什么、为什么接受上游更新；
   - 重新生成 `spec/upstream_archives_sha256.txt`；
   - 更新 `UPSTREAM.md` 中的 HEAD 与日期；
   - 运行 `scripts/validate-archives` 与 `scripts/quality-report` 并记录结果。
4. 上游新增的档案指南如涉及华人/中国相关地区，优先评估是否纳入 `archives/` 并在 `archives/README.md` 与 `spec/03_archive_coverage.md` 中登记；若与现有 21 篇重叠，明确取舍而不是静默覆盖。
5. 不自动合并上游对数据模型、脚本或隐私规则的变更；本仓库的“不编造、不自动合并、在世者默认排除、非亲生关系保留”原则优先。
6. 任何上游同步都必须保留：`LICENSE` 原文、本仓库新增指南的 `verification_status` 诚实标注、以及隐私审计与合成标记检查。

## 许可与署名

- 上游 `LICENSE`（MIT，Copyright (c) 2026 Matt Prusak）逐字节保留在根目录。
- 上游指南的著作权属于上游作者；本仓库新增内容同样按 MIT 许可发布，详见 [LICENSE](LICENSE)。
- 引用第三方网站、档案影像、出版物与数据库时，请遵守各自版权、许可与机构条款；本仓库不重新分发受限档案影像。
- 所有 `fixtures/` 与 `examples/` 中的人物、宗族、档案号、机构、事件与日期均为纯虚构示例，与任何真实个人、家族或馆藏无关。
