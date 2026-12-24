# 验收案例 C：跨境大陆—香港—台湾（澄海下林林氏，纯虚构）

> **纯虚构声明**：本案例中的姓名（林阿水、林春生、林春梅、郑志豪、林小燕、林建宏）、地名（澄海下林、香港九龙、台北）、族谱《澄海下林林氏家乘》残卷、户籍誊本摘录、馆藏、档号与日期均为虚构，不对应任何真实个人、宗族、地方或机构。  
> 配套数据：[fixtures/demo-vault](../fixtures/demo-vault/README.md) 的 `P000012`–`P000020`、`FAM000005/6/7`、`CLAN0002`、`SUR0002`、`JIAPU0002`、`PLACE0002–PLACE0004`、`SRC0005–SRC0007`、`DOC0002`、`TRN0002`、`MIG0002/3`、`HYP0003`。  
> 配套教程：[guides/tutorial-case-c-cross-border.md](../guides/tutorial-case-c-cross-border.md)。

## 1. 验收目标

验证工具箱在“大陆—香港—台湾”三地资料交叉的情况下：

1. 三地的祖籍地、迁移路线与来源分别登记（`PLACE0002`、`PLACE0003`、`PLACE0004`、`MIG0002`/`MIG0003`、`SRC0005–SRC0007`），不把“大陆—香港—台北”压缩成一条路线；
2. `uxorilocal`（入赘/从妻居）与子女关系保持分离；`P000018` 的 `adopted` 有原文说明，不是默认亲生；
3. 族谱残卷的 OCR 草稿保持 `lead`/`speculative` 与 `[?]`，人工复核后方可转录；
4. `HYP0003`（郑志豪 vs “林志豪”）保持 `lead`/`speculative`，不合并人物或确认别名；
5. 在世者 `P000020` 私有且默认 GEDCOM 排除；
6. 时间线中的冲突（如出生年 vs 入境年龄）保留并在 `Open_Questions.md` 记录，不静默合并。

## 2. 虚构输入

- 口述（`SRC0005` 附近的访谈整理，虚构）：祖上从广东澄海“下林”迁到香港九龙，1955 年前后再迁台北；有一支入赘改姓。
- 族谱残卷（`SRC0005`、`JIAPU0002`、`DOC0002`、`TRN0002`）：《澄海下林林氏家乘》残卷，民国年间抄本，仅存第 5 页，缺其余页；残卷内文字为 OCR 草稿（`status: lead`、`evidence_tier: speculative`、`ocr_generated: true`）。
- 香港户籍誊本摘录（`SRC0006`）：1946 年林阿水迁港线索（`archive_record`，`secondary`）。
- 台北户籍誊本摘录（`SRC0007`）：1955 年林春梅迁台线索（`archive_record`，`secondary`）。

## 3. 预期实体与关系

| 实体 | 内容 | 处理要点 |
|---|---|---|
| `P000012` 林阿水 + `P000013` 陈玉兰 | `FAM000005`，`patrilocal` | 子女 `P000014` 林春生、`P000015` 林春梅（`biological`，`moderate_signal`/`reviewed`） |
| `P000014` 林春生 + `P000016` 郑秀英 | `FAM000006`，`uxorilocal`（入赘/从妻居） | 子女 `P000017` 郑志豪（`biological`，从母姓郑）；`P000018` 林小燕（`adopted`，带原文/口述说明） |
| `P000015` 林春梅 + `P000019` 周文彬 | `FAM000007`，`neolocal` | 子女 `P000020` 林建宏（`biological`，`living_status: living`，私有） |
| `MIG0002` | 林阿水 1946 年由澄海下林赴香港 | `from_place` 虚构 `PLACE0002`，`to_place` `PLACE0003` |
| `MIG0003` | 林春梅 1955 年由香港赴台北 | `from_place` `PLACE0003`，`to_place` `PLACE0004` |
| `HYP0003` | “郑志豪” vs “林志豪” | `status: lead`、`evidence_tier: speculative`；不合并，不确认别名；`test_plan` 查残卷完整卷册与户籍原件 |

关键：`uxorilocal` 不改变生物关系；`adopted` 不等于亲生，需要非空 `note`。林小燕虽为已故（demo 中 `living_status: deceased`），收养关系仍按敏感/关系诚实原则处理（demo 中 `privacy.level: family`，与真实项目评估）。

## 4. 日期与地名（原文优先）

- 婚姻：`FAM000005.marriage_date.raw = 民國十五年` → 1926（年精度）；`FAM000007.marriage_date` 为 1957-10-10（公历日）。
- 迁移日期为年精度（1946、1955）。
- 地点：`PLACE0002`–`PLACE0004` 保留历史原文与层级；`modern_mapping` 标 `needs_verification`；不把“澄海下林”等直接等同于今地名。

## 5. 执行步骤与可复现命令

```bash
# 1. 校验库
scripts/validate-vault fixtures/demo-vault

# 2. OCR 草稿（保持 lead/speculative，不得当已复核）
scripts/ocr_pipeline --input fixtures/ocr/sample_pages.json \
  --output /tmp/case-c-ocr --backend mock --synthetic \
  --document-id DOC0002 --start-id TRN0002

# 3. 残卷转录检查：TRN0002 应为 lead/speculative，含 [?]
sed -n '1,60p' fixtures/demo-vault/transcriptions/TRN0002-lin-jiapu-p5.md

# 4. 关系与迁移与假设
sed -n '1,120p' fixtures/demo-vault/families/FAM000006*.md
sed -n '1,90p' fixtures/demo-vault/migrations/MIG0002-lin-ashui-to-hongkong.md
sed -n '1,90p' fixtures/demo-vault/hypotheses/HYP0003*.md

# 5. 在世者与 GEDCOM
scripts/gedcom_export fixtures/demo-vault --version 7.0.18 -o /tmp/case-c.ged
scripts/gedcom_validate /tmp/case-c.ged --version 7.0.18 --completeness-vault fixtures/demo-vault --json
grep -c "P000020" /tmp/case-c.ged || echo "P000020 excluded (expected 0)"
```

### 关键预期输出

- `TRN0002` 草稿 `status: lead`、`evidence_tier: speculative`、`ocr_generated: true`、`reviewed_by: null`；包含 `[?]`。
- `P000018` 在 `FAM000006` 的 `FAMC` 下为 `PEDI ADOPTED（无 `_HRRL`）、`NOTE`（7.0.18）；不是 `PEDI BIRTH`。
- `FAM000006` 写家庭 `NOTE` 含 `residence_type: uxorilocal`（入赘/从妻居），不改变子女关系。
- `HYP0003.status: lead`、`evidence_tier: speculative`；`name_match --a "郑志豪" --b "林志豪"` 只产弱候选，不合并。
- 默认导出排除 `P000020`（在世）及 `P000011`/`P000021`。

## 6. 人工复核检查点

- [ ] 三地来源（残卷、港户籍、台户籍）分别登记，未合并同名？
- [ ] `uxorilocal` 与子女 `relation_type` 分开记录？
- [ ] `adopted` 有非空 `note` 并解释不是默认亲生？
- [ ] OCR 草稿未冒充已复核转录？
- [ ] `HYP0003` 未确认别名，未创建“林志豪”这个新人物？
- [ ] 在世者 `P000020` 私有且不在默认导出？
- [ ] 残卷缺页/残缺页已如实记录，没有补全？

## 7. 验收判定

| 验收项 | 判定 |
|---|---|
| 三地路线与来源分离 | 通过 |
| 关系类型诚实（uxorilocal / adopted） | 通过 |
| OCR 草稿不冒充复核 | 通过 |
| 同名假设待查 | 通过 |
| 在世者排除 | 通过 |
| 隐私与合成标记 | 通过 |
