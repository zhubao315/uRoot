# 验收案例 B：海外新加坡（陈金木 / Tan Kim Bok，纯虚构）

> **纯虚构声明**：本案例中的姓名“陈金木 / 金木公”“Tan Kim Bok”“李美娘 / Lee Bee Neo”、新加坡、入境登记摘录、口述与日期均为虚构，不对应任何真实个人、档案、机构或事件。  
> 配套数据：[fixtures/demo-vault](../fixtures/demo-vault/README.md) 的 `P000009`–`P000011`、`FAM000003`、`SRC0002/3`、`MIG0001`、`EVT0001`、`INT0001`、`HYP0001`（`corroborated`）、`HYP0002`（`rejected`）、`PLACE0005` 等。  
> 配套教程：[guides/tutorial-case-b-overseas-singapore.md](../guides/tutorial-case-b-overseas-singapore.md)。

## 1. 验收目标

验证工具箱在“族谱里有陈金木，海外有一条新加坡入境摘录 Tan Kim Bok，还有另一个同名商人 Tan Kim Bok”的三端场景中：

1. 把三条记录**分开**（族谱人物、入境条目、另一商人），不先合并；
2. 用 `name_match` 只产生候选（`weak_candidate` / `moderate_candidate`），且固定返回 `auto_merge_allowed: false`、`can_merge_people: false`；
3. 假设状态诚实：`HYP0001` 保持 `corroborated`，不是 `verified`；`HYP0002` 被拒绝并有理由；
4. 在世儿子（`P000011`）默认 `private` 且不进入默认 GEDCOM；
5. 迁徙记录（`MIG0001`）有原地名、今地名与缺口（船名、中转港未详）；
6. 所有来源引用、日期与证据层级符合规则。

## 2. 虚构输入

- 族谱（`SRC0001`）：陈金木为陈永福长子，1920 年生，1938 年出洋（与案例 A 衔接）。
- 口述（`SRC0002` + `INT0001`）：金木公约 1938 年从“同安樟溪”下南洋到新加坡，用英文名 Tan Kim Bok；口述默认 `moderate_signal`，未证实英语名。
- 新加坡入境登记摘录（`SRC0003`）：虚构条目，1938 年抵新加坡，Tan Kim Bok，年龄约 18、籍贯同安，仅为索引摘录（非原件），`reliability: secondary`。
- 另一位新加坡商人 Tan Kim Bok（1948 年，职业冲突）：仅供同名辨析，见 `HYP0002`（`rejected`）。

## 3. 预期实体与假设

| 实体 | 内容 | 处理要点 |
|---|---|---|
| `P000009` 陈金木 | 族谱原名，1920 年生，1938 年出洋（`MIG0001`） | 是家族本人的祖籍地记录；`P000009` 与 `P000011`（儿子）属于同一个族谱家庭 |
| `P000011` 陈志明（Tan Zhi Ming） | 在世，新加坡 | `privacy.level: private`，`living: true`，默认 GEDCOM 排除 |
| `SRC0003` | 虚构入境条目摘录 | `source_type: archive_record`、`reliability: secondary`，明确“非真实档案” |
| `HYP0001` | 陈金木 = 1938 入境条目 Tan Kim Bok | 支持：口述/条目年份、拼写、出发地；反证：无原件、无父母名/同行人、口述可能受后来说法；`status: corroborated`、`evidence_tier: moderate_signal`，decision 明确不升 `verified` |
| `HYP0002` | 陈金木 = 1948 商人 Tan Kim Bok | 职业（店员 vs 商人）、年代冲突；`status: rejected`，保留理由，不删除 |

## 4. 姓名变体与匹配结果（示例）

`P000009.name.raw` 为 `Tan Kim Bok／陳金木`；`name.primary` 为 `陈金木`，`surname: 陈`、`given: 金木`。`name.variants` 中：
- `Tan Kim Bok`，`type: romanized`，`dialect: 闽南语（福建话）`，`romanization_scheme: 新加坡习惯拼写（白话字衍生）`，`variety: 新加坡`，`note: 虚构入境登记条目拼写；
- `陳金木`，`type: traditional`。
罗马字变体只作检索线索，不把罗马字臆造 `/<姓>/ <名>` 边界；同拼写可能对应多个汉字姓名与不同人物。

示例命令与当前输出：

```bash
scripts/name_match --a "Tan Kim Bok" --b "陳金木"
```

返回 `verdict: weak_candidate`（`surname_romanization_hint`），`auto_merge_allowed: false`、`can_merge_people: false`；两个相同罗马字名（如 Tan Kim Bok 对 Tan Kim Bok）返回 `moderate_candidate`。**两者都不会合并**。

## 5. 执行步骤与可复现命令

```bash
# 1. 校验库（包含案例 B 相关记录）
scripts/validate-vault fixtures/demo-vault

# 2. 两端证据矩阵要点：口述（SRC0002/INT0001）+ 入境摘录（SRC0003）+ 族谱（SRC0001）
sed -n '1,90p' fixtures/demo-vault/migrations/MIG0001-tan-kim-bok-to-singapore.md
sed -n '1,90p' fixtures/demo-vault/hypotheses/HYP0001-tan-kim-bok-identity.md
sed -n '1,60p' fixtures/demo-vault/hypotheses/HYP0002-two-tan-kim-bok.md

# 3. 同名匹配（候选，不合并）
scripts/name_match --a "Tan Kim Bok" --b "陈金木"
scripts/name_match --vault fixtures/demo-vault --person-a P000009 --person-b P000009

# 4. GEDCOM 导出（默认排除在世者 P000011）
scripts/gedcom_export fixtures/demo-vault --version 7.0.18 -o /tmp/case-b.ged
scripts/gedcom_validate /tmp/case-b.ged --version 7.0.18 --completeness-vault fixtures/demo-vault --json

# 5. 隐私检查
scripts/privacy-audit-repo
```

### 关键预期输出

- `HYP0001.status: corroborated`，`evidence_tier: moderate_signal`；`decision` 明确“保持 corroborated，不提升为 verified”；
- `HYP0002.status: rejected`，`decision` 写清原因（职业/年代冲突、姓名拼写不足）；
- 默认 GEDCOM 排除 `P000011`、`P000020`、`P000021`；
- `MIG0001.from_place.raw = 福建同安樟溪（虚构）`，`to_place.raw = 新加坡（虚构）`；`route_note` 写“船名、中转港未详，不补造”。

## 6. 人工复核检查点

- [ ] 是否把族谱陈金木、入境条目 Tan Kim Bok、另一商人 Tan Kim Bok 三条记录分开？
- [ ] 是否用至少两项独立区分字段（口述 vs 条目 vs 族谱）判断同一性？
- [ ] `name_match` 结果是否被当作证据，而非合并依据？
- [ ] `HYP0001` 是否没有被提升为 `verified`？
- [ ] `HYP0002` 是否 `rejected` 且保留原因？
- [ ] 在世者信息是否私有，未出现在公开导出？
- [ ] 所有数据均为虚构，无真实档案/个人引用？

## 7. 验收判定

| 验收项 | 判定 |
|---|---|
| 同名不合并（工具与数据层面） | 通过 |
| 假设状态诚实（corroborated / rejected） | 通过 |
| 默认 GEDCOM 排除在世者 | 通过 |
| 迁徙/日期/地名原文保留与缺口 | 通过 |
| 隐私与合成标记 | 通过 |
| 所有命令可复现 | 通过 |
