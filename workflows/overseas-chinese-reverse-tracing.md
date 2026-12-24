# 工作流：海外华人反向寻根（Overseas Chinese Reverse Tracing）

> 适用：家族已在海外（新加坡、马来西亚、印尼、泰国、菲律宾、越南/柬埔寨、美国、加拿大、澳大利亚、欧洲、拉美等），只知道英文/当地拼写、侨居地信息，想追溯祖籍地与本支来源。  
> 相关：[海外华人研究总论](../archives/diaspora/chinese-diaspora-research.md)、[提示词 13](../prompts/13-overseas-reverse-tracing.md)、[复核卡 13](../review-cards/13-overseas-reverse-tracing.md)、[用户模板：海外华人反向寻根](../prompts/user-templates/overseas-chinese-reverse-tracing.md)、[迁徙事件](../reference/migration-events.md)

## 输入

- 海外已知信息：姓名拼写（含变体/旧拼写）、出生/死亡/结婚日期与地点、侨居地住址/街区/种植园/矿场、职业、配偶/子女/父母名、社团/会馆/庙宇/墓园/学校/教堂名称。
- 祖籍线索：口述地名（如“同安”“澄海”）、方言群、祠堂/堂号/字辈、旧证件/侨批/墓碑文字、移民/入境/归化/人口普查记录。
- 家族物件的照片/扫描（墓碑、证件、店铺招牌、会馆名册）。

## 步骤

1. **建立两端清单**：左列侨居地线索（国家/州府/街区、年代、机构、姓名拼写），右列祖籍地线索（县/村、方言、姓氏、字辈、堂号、年代）。不要先假设两端已经连上。
2. **选择对应侨居地指南**：从 [archives/README.md](../archives/README.md) 的 diaspora 入口找国家篇（如 [新加坡](../archives/diaspora/singapore.md)、[美国](../archives/diaspora/united-states-chinese.md)、[印尼](../archives/diaspora/indonesia.md)），按指南列出的机构、入口、字段与关键词检索；所有新指南为 `desk_checked`，先核对入口与规则。
3. **列姓名变体与方言假设**：用 [方言罗马字表](../reference/dialect-romanization-glossary.md) 与 [中文姓名与罗马字](../reference/chinese-naming-and-romanization.md) 列出可能汉字/拼写（含旧荷兰拼写、西班牙转写、泰文/越南文/当地姓名、教名、商号、“Ah”前缀、姓与名倒置）。**同拼写可能多姓；不同拼写可能同人。**
4. **检索两端记录**：
   - **侨居地端**：移民/入境、归化、人口普查、纳税/选民/兵役、出生/婚姻/死亡登记、报纸、会馆/华校/庙宇/墓园、口述史、法院/排华案件、种植园/矿场/铁路公司记录；
   - **祖籍地端**：族谱、侨批/银信、方志、祠堂/祖墓碑刻、侨联/宗亲会、地方户籍（按可用与开放规则）；
   - 先查索引/目录，再按指南确认原件或复制件获取路径。
5. **做证据矩阵**：为每个候选人物（如“Tan Kim Bok”）列：来源、日期、地点、登记姓名、年龄/生年、出生地/祖籍、父母/同行人、职业、住址、可区分字段。把“哪条记录支持他是谁”与“哪条只支持他在某地”分开。
6. **用 AI 辅助整理（可选）**：把去标识化后的资料喂给 [提示词 13](../prompts/13-overseas-reverse-tracing.md) 或 [用户模板：海外华人反向寻根](../prompts/user-templates/overseas-chinese-reverse-tracing.md)；要求列出候选对应、支持/反证、至少两项独立区分字段、下一步查法。按 [复核卡 13](../review-cards/13-overseas-reverse-tracing.md) 自检。
7. **记录假设与验证**：身份对应（陈金木 = Tan Kim Bok）写入 `hypothesis`，附支持/反证与 `test_plan`；不把 `corroborated` 升为 `verified`，除非有强证据 + 多源独立 + 人工复核（见 [证据与置信度](../reference/evidence-and-confidence.md)）。
8. **工具辅助**：
   ```bash
   scripts/name_match --a "Tan Kim Bok" --b "Chen Jinmu"
   scripts/name_match --vault /path/to/my-vault --person-a P000009 --person-b P000011
   scripts/calendar_convert --raw "民國二十年"
   ```
   `name_match` 永不自动合并；仅罗马字匹配最多 `moderate_candidate`。
9. **记录迁徙与来源**：按阶段建 `migration`（出发/抵达/再迁徙/返乡），每个来源建 `source` 并写中文引用与访问日期；阴性检索也记录。
10. **隐私与伦理**：在世者、难民/无证/排华个案、收养/过继等敏感内容设 `private`/`sensitive: true`；公开前按 [分享前清单](../checklists/share-safely.md) 审查；历史档案中的种族主义用语只作批判性引用，不沿用污名标签。

## 人工复核检查点

- [ ] 两端线索是否分开，没有先入为主把某人认作祖先？
- [ ] 是否使用了至少两种独立区分字段（父母名、出生年、兄弟名、祖籍村、同日/同船等）？
- [ ] 是否考虑了同名不同人、年龄不符、性别不符、地点不符的反证？
- [ ] 是否查阅了原指南对应国家/地区的机构与规则，而非只看 AI 说法？
- [ ] 是否记录了阴性结果与访问日期？
- [ ] 在世者/敏感历史内容是否已私有化/匿名化？
- [ ] 是否保留了拼写原文（含旧拼写）与方言/方案说明？

## 输出

- 两端证据矩阵与姓名变体表。
- `source`/`migration`/`event`/`hypothesis` 记录；人物关系仍为 `lead`/`moderate_signal` 或已人工复核的 `corroborated`。
- 下一步检索清单（具体机构/目录/关键词/需要人工补问的家族信息）。

## 禁止事项

- 不因姓名相似、同姓、同乡、同堂号、同字辈就合并人物或宣布找到祖先。
- 不让 AI 编造入境记录、档号、船名、会馆名册或“祖籍村”。
- 不把印尼/泰国/菲律宾/越南等地的当地姓名变化当作“改姓即同宗”的证明。
- 不把受限档案影像上传到第三方 AI；不公开在世者与敏感难民/排华个案身份。
