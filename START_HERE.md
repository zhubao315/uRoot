# 从这里开始 / START HERE

> 你不需要先成为历史学家，也不需要先买任何软件。先用一周时间把“已知、未知、想查、能给谁看”弄清楚，再开始添加祖先。

## 第 0 步：选一个入口

- **第一次寻根**：按本页顺序走。
- **只想先看看模板**：打开 [vault-template/Home.md](vault-template/Home.md)。
- **想先读故事**：跳到三个纯虚构案例——[大陆宗族 A](examples/case-a-mainland-clan.md)、[新加坡海外华人 B](examples/case-b-overseas-singapore.md)、[大陆—香港—台湾跨境 C](examples/case-c-cross-border.md)。
- **想直接用 AI**：先读 [prompts/README.md](prompts/README.md)，再选一个可复制模板，例如 [祖籍地调查](prompts/user-templates/ancestral-origin-investigation.md)。
- **繁体中文**：[START_HERE.zh-TW.md](START_HERE.zh-TW.md)。
- **DNA 亲缘研究（0.0.7 起）**：先读 [spec/dna-privacy-and-consent.md](spec/dna-privacy-and-consent.md) 与 [spec/dna-research-engine.md](spec/dna-research-engine.md)。DNA 只导出授权 CSV/TSV 摘要，不导入原始基因型；共享 cM 不唯一确定亲属称谓，DNA 不自动改写家谱。
- **公开研究数据目录（0.1.0）**：先看 [公开资源中心](https://zhubao315.github.io/uRoot/research-center.html) 与 [spec/open-research-data-hub.md](spec/open-research-data-hub.md)。29 个来源登记、A–I 许可分级、14 个专题索引与文献库；授权未知只建索引，不下载、镜像或发布第三方数据。
- **祖源知识平台（1.0.0）**：先看 [首页](https://zhubao315.github.io/uRoot/) 的姓氏、宗族、家谱、Y-DNA 树、迁徙、祖源服务与[公开资源中心](https://zhubao315.github.io/uRoot/research-center.html)；13 组路线图与验收见 [docs/roadmap/1.0-ancestry-platform/](docs/roadmap/1.0-ancestry-platform/)。公开实体仅作研究线索（同姓≠同宗、同宗说法≠已证血缘、史实确凿≠世系已证），不自动写入 Vault、不合并人物。

## 第 1 步：先读三篇，不要先建树

1. [什么是寻根：先找证据，再连关系](guides/beginner-01-what-is-root-tracing.md)
2. [用 Obsidian 建一个自己的研究库](guides/beginner-02-obsidian-setup.md)（不想用 Obsidian 就看 [无 Obsidian 方案](guides/no-obsidian-setup.md)）
3. [AI 能做什么、不能做什么](guides/beginner-06-ai-responsibly.md)

记住三条底线：

- **不编造**：不知道的写“未知/待查”，不要为了表格完整而补名字、日期或村落。
- **不凭名字合并**：中文同音、方言罗马字相同、同姓同乡都可能是不同人。
- **不公开在世者**：`living_status` 为 `living` 或 `unknown` 的人物默认私有，不进公开导出。

## 第 2 步：建立你的库与边界

```bash
cp -r vault-template ~/Documents/my-roots
```

用 Obsidian 打开 `~/Documents/my-roots`，依次填写：

- `Research_Strategy.md`：最想回答的 3 个问题、已知事实、未知缺口；
- `Privacy_and_Sharing.md`：家族中谁能看、哪些内容不能公开、如何匿名化；
- `Open_Questions.md`：待问长辈、待查档案、待核对文献；
- `_meta/uRoot-vault.yml`：把 `fictional` 保持为 `false`，填你自己的 `vault_id`。

对照 [第一周清单](checklists/first-week.md) 完成后再添加第一位祖先；添加每一人前先过一遍 [添加祖先之前](checklists/before-you-add-an-ancestor.md)。

## 第 3 步：采集口述与家庭材料

- 先问长辈，再查档案：[采访长辈](guides/beginner-04-interview-elders.md) 与 [口述访谈清单](checklists/interview-elders.md)。
- 记录口述时保留方言称呼、地名原文、物件与照片，不要诱导长辈给出“正确答案”。
- 任何录音、引用、分享范围都要事先取得同意；敏感内容默认私有。
- 给每份材料建一个 `SRC` 来源记录；给扫描件建 `DOC`，给逐页转录建 `TRN`。

## 第 4 步：读族谱与处理扫描件

- 先读卷首、目录、凡例、跋，再看世系表：[怎样读一部族谱](guides/beginner-03-read-a-jiapu.md)。
- 使用 [族谱扫描分析工作流](workflows/jiapu-scan-analysis.md) 与 [扫描/OCR 清单](checklists/scan-and-ocr.md)。
- OCR 只产草稿：保留 `[?]` 标记，对照原图人工复核；不要把草稿升级为 `reviewed`。
- 遇到“出继/入继/承祧/螟蛉”等关系，使用 `jisi`、`lineage_designated`、`adopted` 等类型并写原文说明，不要统一写成 `biological`。

## 第 5 步：查档案与联系机构

- 先看 [archives/README.md](archives/README.md)，按祖籍地（大陆/港澳台）与侨居地两端选指南。
- 查档前列出关键词、旧地名、姓名变体与年代范围；查档后记录“查到了什么”和“没查到什么”。
- 起草请求前读 [查档请求清单](checklists/archive-request.md)，发送前在官网核实机构名称与联系方式。
- 到馆或远程复制规则见 [到馆与远程查档](guides/beginner-05-archive-visit-and-remote-request.md)。

## 第 6 步：整理、验证、导出

- 每条主张写清来源、证据层级与状态；对照 [证据与置信度](reference/evidence-and-confidence.md)。
- 日期、地名、姓名都保留原文，规范值另存；工具见 [历法换算](reference/calendar-conversion.md)、[历史地名](reference/historical-place-mapping.md)、[姓名与罗马字](reference/chinese-naming-and-romanization.md)。
- 定期运行：

```bash
scripts/validate-vault ~/Documents/my-roots
```

- 要导出 GEDCOM 时先运行隐私审查并确认导出范围；默认排除在世者与状态未知者，详见 [GEDCOM 导出](reference/gedcom-chinese-export.md) 与 [安全分享清单](checklists/share-safely.md)。

## 第 7 步：用 AI 的正确姿势

1. 从 [prompts/README.md](prompts/README.md) 选提示词或 [用户模板](prompts/user-templates/ancestral-origin-investigation.md)。
2. 只提供必要信息；粘贴前移除在世者证件号、住址、联系方式与受限档案影像。
3. 把输出当草稿，逐项对照 [复核卡](review-cards/README.md) 与原始来源。
4. 用 [核验 AI 结论清单](checklists/verify-ai-findings.md)，通过人工复核后才写入主库或升级状态。

## 三个虚构案例（可以照着做）

| 案例 | 情景 | 可以学到 |
|---|---|---|
| [案例 A：大陆宗族](examples/case-a-mainland-clan.md) | 福建同安樟溪陈氏，族谱、墓碑、方志与 1950 年代 reunion | 世系表释读、非亲生关系、地名与日期保留 |
| [案例 B：新加坡海外华人](examples/case-b-overseas-singapore.md) | 闽南陈氏经新加坡、马来西亚与印尼，Tan Kim Bok 同名辨析 | 英文/方言姓名变体、两端口径、同名不合并 |
| [案例 C：跨境家族](examples/case-c-cross-border.md) | 大陆—香港—台湾三地亲属与迁移 | 跨境时间线、隐私分级、GEDCOM 导出排除规则 |

案例教程：[A](guides/tutorial-case-a-mainland-clan.md) · [B](guides/tutorial-case-b-overseas-singapore.md) · [C](guides/tutorial-case-c-cross-border.md)。所有人物、档案号与事件均为虚构，不对应真实个人或馆藏。

## 常用入口速查

- 工作流：[开始寻根](workflows/getting-started.md)、[祖籍调查](workflows/ancestral-origin-investigation.md)、[海外反向寻根](workflows/overseas-chinese-reverse-tracing.md)、[证据复核](workflows/evidence-review.md)
- 参考：[数据模型](reference/vault-data-model.md)、[隐私与在世者](reference/privacy-and-living-persons.md)、[来源引用](reference/source-citation-zh.md)、[档案维护](reference/archive-maintenance.md)
- 规范：[产品愿景](spec/00_product_vision.md)、[范围与原则](spec/01_scope_and_principles.md)、[验收报告](spec/acceptance-report.md)
- 校验与测试：`scripts/validate-repo`、`scripts/validate-vault`、`scripts/validate-archives`、`scripts/validate-prompts`、`scripts/privacy-audit-repo`、`scripts/quality-report`

## 最后提醒

寻根不是“把树填满”。它是记录已知、承认未知、保留反证、尊重在世者，并在每一次结论旁写下“我为什么相信它”。慢一点，但每一步都能复核。
