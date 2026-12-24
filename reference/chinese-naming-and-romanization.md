# 中文姓名与罗马字 / Chinese Naming and Romanization

> 适用：解读族谱、墓碑、户籍、护照、入境记录、报刊、会馆名册与口述中的中文姓名。  
> 相关：[方言罗马字表](dialect-romanization-glossary.md)、[数据模型](vault-data-model.md)、[同名辨析工作流](../workflows/evidence-review.md)

## 一句话原则

**中文姓名不是一串字符，而是一组有语境的名字。** 谱名、字、号、乳名、侨居名、教名、商号、方言罗马字与当地拼写可能同时存在；罗马字只是声音线索，**不是汉字身份证明，更不能单独用来合并人物**。

## 名字的层次

| 类型 | 说明 | 记录方式 |
|---|---|---|
| 谱名 / 大名 | 族谱世系表与字辈用字；最常用于正式世系 | `name.raw` / `genealogical_form` 变体 |
| 字 | 成年后取的表字，常与“名”意义相关 | `variants[].type: courtesy` → 现有 `courtesy` |
| 号 / 别号 | 自号、雅号、行号，常见于碑刻、书画、诗文 | `variants[].type: art_name` 或 `alias` |
| 乳名 / 小名 | 家庭称呼，可能含“阿”“妹”“狗”等 | `variants[].type: childhood` |
| 排行 / 行第 | “长房”“三公”“老四”等宗族排行 | 写入正文或 `variants`（`type: other`），不冒充名字 |
| 侨居名 / 当地名 | 英文名、泰名、印尼名、西文名、教名 | `alias` / `immigrant_name` / `official` |
| 字辈名 | 按字辈诗用字取的名 | 用 `SURNAME.zibei` 对照，不凭字辈合并宗支 |
| 女性称谓 | “某门某氏”“陈氏”“阿妹”等，可能无完整名讳 | 原文保留，不补造名；`maiden` / `married` 标注 |
| 商号 / 堂号 | 店铺、商行、堂名可替代人名出现在档案中 | 记录为 `alias` 并注明性质 |
| 罗马字 / 外文拼写 | 方言、教会罗马字、殖民听写、当地拼写 | `variants[].type: romanized` + `dialect`/`romanization_scheme`/`variety` |

`scripts/huaren/vault.py` 允许的变体 `type`：`simplified`、`traditional`、`alias`、`courtesy`、`art_name`、`childhood`、`genealogical_form`、`married`、`maiden`、`immigrant_name`、`romanized`、`dialect`、`official`、`other`。注：模型里没有单独的 `zi`/`hao` 顶层键；字、号通过 `variants` 的 `type` 记录（`courtesy`、`art_name` 等）。

## 字段建议

```yaml
name:
  raw: 陳永福                  # 最先看到的原文写法
  primary: 陈永福              # 当前最可靠的标准写法
  simplified: 陈永福
  traditional: 陳永福
  surname: 陈
  given: 永福
  variants:
    - text: 永福公
      type: other              # 模型没有单独的“尊称”枚举；用 other 并在 note 说明
      note: 碑刻尊称（虚构示例）
    - text: Tan Eng Hock
      type: romanized
      dialect: 闽南语
      romanization_scheme: 殖民官员听写/英文习惯拼写
      variety: 同安
      source_ids: [SRC0003]
      note: 入境记录拼写（虚构）；同拼写可能对应其他汉字
```

变体 `type` 没有 `honorific`；如遇尊称（“公”“府君”“某翁”），请用 `other` 并在 `note` 写清性质。正确可用的变体示例见 [fixtures/demo-vault 人物 P000001](../fixtures/demo-vault/people/P000001-chen-yongfu.md) 与 P000009（Tan Kim Bok，虚构示例）。

## 方言罗马字：为什么不能一对一

1. **一个汉字有多个方言读音**：陈在闽南/潮州/粤语/客家等环境下可能拼成 Tan、Chan、Chin、Ting、Tran 等。
2. **一个拼写对应多个汉字**：Tan 可对应 陈、谭、谈 等；Wong 可对应 黄、王；Ng 可对应 吴、伍、黄（部分方言）；Lim 可对应 林、临 等。
3. **历史拼写制度不同**：教会罗马字、殖民官员听写、马来文/印尼文拼写改革（oe→u、tj→c、dj→j）、越南文、泰文音译、菲律宾西班牙文转写、英语听写（“Ah”前缀、姓与名倒置）。
4. **同一个人在不同年份可能换拼写**：入境登记、人口普查、归化、报刊、墓碑与社团名册常不一致。
5. **改名与当地化**：印尼、泰国、菲律宾、越南、柬埔寨等地的华人家庭可能改用当地姓名或把姓缩为一个音节；要结合改名文件、口述与旧名册，不能只看今天的姓。

## 检索策略

- 先向长辈确认：**中文姓、字辈、方言群、祖籍县村、出洋前后名字**。
- 为每个人建立“姓名变体表”：原文、来源、年代、语言/方言、拼写方案、可能对应的汉字范围、**不合并理由**。
- 检索时同时用：中文繁体/简体、方言罗马字、英文/当地拼写、旧拼写（如 oe/tj/dj）、商号、字号与“Ah + 名”。
- 对英文记录尝试姓与名倒置、拆写、连写，以及“姓+名”“名+姓”“名+父亲名”等顺序。
- 同姓、同乡、同堂号、同字辈只是检索方向，不是合并依据。

## 同名与近音：如何防误合

只有姓名相同/相近，**最多**形成候选。请看 [reference/evidence-and-confidence.md](evidence-and-confidence.md) 与 [checklists/verify-ai-findings.md](../checklists/verify-ai-findings.md)，并检查：

- 生卒年与年龄是否相容（而非强行“约数”使之相容）；
- 父母、配偶、子女、兄弟名是否至少两项独立吻合；
- 地点（祖籍村、住址、街区、港口）与职业是否一致；
- 来源是否独立（同一人不同件 ≠ 多人互证）；
- 是否可能是同名的不同房支、不同世代或不同方言群；
- 是否有反证（年龄冲突、地点不符、时间线不可能）。

`scripts/name_match` 只输出 `strong_candidate`（汉字完全一致）/`moderate_candidate`（罗马字完全一致）/`weak_candidate`（词元重叠或姓的罗马字提示）；**任何情况下 `auto_merge_allowed` 与 `can_merge_people` 都为 `false`**；仅罗马字匹配最高 `moderate_candidate`。

```bash
scripts/name_match --a "陳永福" --b "陈永福"
scripts/name_match --a "Tan Eng Hock" --b "Chen Yongfu"
```

## 女性祖先

- 传统族谱可能只写“某氏”“某门某氏”“长女适某”，或只记夫家姓氏。
- 先查本姓、父名、兄弟名、婚姻日期与地点；不要把夫姓当本姓，也不要补造名讳。
- 墓碑、婚书、户籍、教会登记、报刊婚礼启事与口述可能补足线索。
- 入赘/从妻居（`uxorilocal`）与子女改姓需按原文记录，不凭现代习惯推断。

## 常见错误清单

- 把“Tan Kim Bok”只对应为“陈金木”一个汉字写法——错误，应写可能范围与来源。
- 把“Ah”当名字开头——在早期英文记录中常是称谓/前缀或习惯写法，不等于法定名的一部分。
- 把字、号、谱名、侨居名当作不同的人。
- 把“某门某氏”补成完整姓名。
- 仅凭字辈用字相同就认定同宗。
- 把现代汉语拼音当作 19 世纪档案中的拼写去硬搜。

## 与其他工具的衔接

- 数据模型：[vault-data-model.md](vault-data-model.md)
- 方言表：[dialect-romanization-glossary.md](dialect-romanization-glossary.md)
- 提示词 04：`prompts/04-chinese-name-variants.md`；16：`prompts/16-same-name-disambiguation.md`
- 复核卡：`review-cards/04-chinese-name-variants.md`、`review-cards/16-same-name-disambiguation.md`
