# 教程案例 B：海外新加坡（Tutorial Case B — Overseas Singapore）

> **纯虚构教学案例**：陈金木/Tan Kim Bok、李氏家庭、新加坡入境条目、访谈、查档答复与日期均为虚构，不对应真实个人、家族、馆藏或档案。  
> 配套数据：[fixtures/demo-vault/](../fixtures/demo-vault/README.md)（`P000009`–`P000011`、`FAM000003`、`SRC0003`、`MIG0001`、`EVT0001`、`INT0001`、`HYP0001`、`HYP0002`、`PLACE0005` 等）。  
> 对应验收案例：[examples/case-b-overseas-singapore.md](../examples/case-b-overseas-singapore.md)。相关：[海外反向寻根工作流](../workflows/overseas-chinese-reverse-tracing.md)、[提示词 13](../prompts/13-overseas-reverse-tracing.md)、[复核卡 13](../review-cards/13-overseas-reverse-tracing.md)、[用户模板](../prompts/user-templates/overseas-chinese-reverse-tracing.md)

## 场景设定（虚构）

- 家族口述：金木公约 1938 年从“同安樟溪”下南洋到新加坡；在新加坡用英文名 **Tan Kim Bok**；1948 年前后在咖啡店做工；1999 年在新加坡去世。口述还说“新加坡另有一个同名 Tan Kim Bok 做橡胶生意”，但弄不清是不是同一人。
- 已有材料（虚构）：
  - 祖籍地族谱页：陈金木，民国九年生（1920），陈国梁之子（`SRC0001`）；
  - 新加坡入境登记摘录（1938 年，姓名 Tan Kim Bok，年龄约 18，出生于福建同安，同行人未详）——`SRC0003`，仅**索引摘录**，未见原件；
  - 长辈访谈（`INT0001`、`SRC0002`，虚构）；
  - 一份 1948 年另一位新加坡商人 Tan Kim Bok 的报纸/名录线索（`HYP0002`，虚构）。
- 目标问题：
  1. 陈金木与 1938 年入境条目 Tan Kim Bok 是否同一人？证据够到哪一级？
  2. 1948 年新加坡商人 Tan Kim Bok 是否同一人？
  3. 如何继续查原件与下游来源？

## 步骤 1：先分层，不要先合并

- 陈金木（`P000009`）：祖籍地族谱中人物，1920 年生，1938 年出洋（`MIG0001`）。
- Tan Kim Bok（1938 入境）：一个**记录中的姓名/条目**（`SRC0003`），不一定等于族谱中的陈金木。
- Tan Kim Bok（1948 商人）：另一条记录（`HYP0002` 的考察对象）。
- 三者先在文档/假设里分开；`scripts/name_match` 只做候选，**永不合并**：
  ```bash
  scripts/name_match --a "Tan Kim Bok" --b "陈金木"
  scripts/name_match --a "Tan Kim Bok" --b "Tan Kim Bok"
  ```
  对 `P000009` 与同库其他人物（如 `P000011` 在世儿子）做姓名比较也只产生候选/非候选，绝不自动合并或建立亲子。

## 步骤 2：建人物与家庭（含在世的隐私处理）

- `P000009` 陈金木（族谱原名），姓名变体：
  - `Tan Kim Bok`，`type: romanized`，`dialect: 闽南语`，`romanization_scheme: 英文/马来亚殖民时期习惯拼写（虚构示例）`，`variety: 同安`，`source_ids: [SRC0003, SRC0002]`，`note` 说明只作检索线索、同拼写可能对应其他汉字。
- `P000010` 李美娘（Lee Bee Neo，虚构），配偶；`FAM000003`（`residence_type: neolocal`）。
- `P000011` 陈志明（Tan Zhi Ming，`living_status: living`），儿子 → `relation_type: biological`，`privacy.level: private`、`privacy.living: true`。案例中**不公开**其生日/住址/职业细节；GEDCOM 默认排除。
- 族谱中的 `P000009` 与父母链接：`P000009` 是 `FAM000001`（陈永福/王秀英）的子女（`biological`，族谱载），衔接案例 A。

## 步骤 3：建来源、迁徙与口述

- `SRC0003` 入境索引摘录：`source_type: archive_record`、`reliability: secondary`（索引摘录非原件）、`citation` 明确“虚构教学模拟，非真实档案”。
- `SRC0002` 与 `INT0001`：口述访谈（虚构），`consent.recorded: true`、`sharing_scope: family_only`、`anonymize: true`、`key_claims` 每条 `moderate_signal` + `note`（“与入境索引在年份/拼写上部分吻合，仍待原件”）。
- `MIG0001`：`migration_type: overseas`、`date` 1938 年（原文/精度年）、`from_place` 同安樟溪（虚构，`PLACE0001`）、`to_place` 新加坡（虚构，`PLACE0005`）、`route_note` 写“据口述与入境索引摘要；船名、港口未详，不补造”。
- `EVT0001`：1948 年在新加坡咖啡店任店员（口述/二手，`moderate_signal`，`status: reviewed` 或按实际）。
- `PLACE0005` 新加坡（虚构示例场景）：保留 `historical_hierarchy`（海峡殖民地/新加坡）与 `names`，不填不实坐标。

## 步骤 4：假设与反证（核心）

1. **`HYP0001`（陈金木 = 1938 入境 Tan Kim Bok）**：
   - 支持：口述 1938 年从樟溪下南洋（`SRC0002`）；入境索引 1938 年 Tan Kim Bok，约 18 岁、出生于福建同安（`SRC0003`）；拼写与年份/出发地吻合（虚构）。
   - 反证/缺口：族谱未载英文名；入境索引缺父母名/出生年原件；口述与索引可能非独立（口述可能受家族后来说法影响）；同行人未详。
   - 结论：`status: corroborated`、`evidence_tier: moderate_signal`；`decision` 明确“保持 corroborated，不提升 verified”。`test_plan`：调阅入境原件核对出生年/父母名/同行人；找 1938 年前后署名 Tan Kim Bok 的侨批或会馆登记。
2. **`HYP0002`（陈金木 = 1948 年商人 Tan Kim Bok）**：职业（店员 vs 商人）、年代与记录语境冲突；同名拼写不足以合并 → `status: rejected`、`decision` 写清理由，保留记录以免以后重复误认。
3. **姓名候选**：用 `name_match` 只列候选；`auto_merge_allowed: false`、`can_merge_people: false`。

## 步骤 5：AI 辅助与复核（可选）

- 把去标识化的两端信息交给 [用户模板：海外华人反向寻根](../prompts/user-templates/overseas-chinese-reverse-tracing.md) 或 [提示词 13](../prompts/13-overseas-reverse-tracing.md)：要求输出两端证据矩阵、姓名变体、至少两项独立区分字段、反证与下一步；不得编造入境原件、船名、会馆名册或“确认同一人”。
- 用 [复核卡 13](../review-cards/13-overseas-reverse-tracing.md) 检查：AI 是否把 `corroborated` 说成 `verified`？是否补出“父母名/船名/具体日期”？如有，删去并标未见来源。

## 步骤 6：查档请求与阴性/缺口

- `REQ0001`（虚构同安宗亲会资料室）仅涉及卷首咨询，与本案例区隔；本案下一步可向新加坡国家档案馆（按 [archives/diaspora/singapore.md](../archives/diaspora/singapore.md) 的官方入口与规则）查入境系列原件；指南为 `desk_checked`，先核实开放/复制/费用规则。**不要直接使用虚构馆藏号作为真实请求。**
- 缺口列表：入境原件（出生年/父母名/同行人）、船单、侨批、会馆/华校记录、墓园记录、1948 商人条目完整上下文、口述中“同乡/船名”追问。

## 步骤 7：隐私与导出

- `P000011` 在世：`private`，不在公开文件写出生日期/学校/工作/住址；GEDCOM 默认导出排除（demo 导出报告 `excluded_living_or_unknown: [P000011, P000020, P000021]`）。
- `--include-living` 仅在经授权本地私有副本使用；不要提交/公开。
- 分享前按 [分享前清单](../checklists/share-safely.md)。

## 人工复核检查点

- [ ] 是否把“记录中的 Tan Kim Bok”与“族谱里的陈金木”分开，未自动合并？
- [ ] 姓名变体写全方言/拼写方案/variety/来源，且说明一对多风险？
- [ ] `HYP0001` 是否保持 `corroborated`（未到 `verified`）？`HYP0002` 是否 `rejected` 且理由清楚？
- [ ] 是否记录了至少两项独立区分字段的缺口（父母名/出生年/同行人）？
- [ ] 在世者信息是否私有且不在默认导出/公开材料？
- [ ] 是否所有档案/馆藏/日期都标注虚构或实际来源，没有把示例当真实档号？

## 本案例对应数据（虚构演示库）

- 人物：`P000009` 陈金木（Tan Kim Bok）、`P000010` 李美娘、`P000011` 陈志明（在世，私有）。
- 家庭：`FAM000003`；迁徙：`MIG0001`；事件：`EVT0001`；访谈：`INT0001`；来源：`SRC0002`、`SRC0003`；假设：`HYP0001`（corroborated）、`HYP0002`（rejected）；地点：`PLACE0005`。
