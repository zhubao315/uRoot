# 清单：添加祖先/人物之前（Before You Add an Ancestor）

> 每次在库里新建/修改人物或家庭前，花 2 分钟过一遍，能避免大多数“编造祖先”“关系失真”“隐私泄漏”。  
> 相关：[数据模型](../reference/vault-data-model.md)、[证据与置信度](../reference/evidence-and-confidence.md)、[复核卡 08](../review-cards/08-evidence-and-hypotheses.md)、[验证 AI 发现清单](verify-ai-findings.md)

## 1. 身份与来源

- [ ] 我有至少一个来源（口述、族谱页、碑刻、档案、证件、书目）支持此人的存在？来源已在 `sources/` 登记并有引用？
- [ ] 姓名原文（`name.raw`）逐字保留（繁体/异体/小名/字号）？主名只是“当前最可靠写法”？
- [ ] 字号/谱名/侨居名/罗马字变体分别记录，罗马字带 `dialect`/`romanization_scheme`/`variety`？
- [ ] 没有把“某氏”“某门某氏”补造名字？没有把夫姓当本姓？
- [ ] 若引用网络族谱/商业平台/AI 输出：只作线索且标 `speculative`/`lead`，未当强证据？

## 2. 关系

- [ ] 每位子女都写了 `relation_type`（`biological`/`adopted`/`step`/`foster`/`jisi`/`lineage_designated`/`unknown`）？
- [ ] 非 `biological` 有非空 `note` 说明原文依据？
- [ ] 没有因为“同姓/同乡/同堂号/同字辈/同名拼音”就合并两人或接上某支？
- [ ] 入赘/从妻居（`uxorilocal`）、改姓、随母姓等有说明，并未被写成非亲生或反过来？
- [ ] 家庭 `partners`/`children` 与人物 `family_ids` 两边互反？同一人在同一家庭未重复、未既是伴侣又是子女？
- [ ] 不确定是否亲子时用了 `unknown` 而非默认 `biological`？

## 3. 日期与地点

- [ ] 日期保留原文（`raw`）、历法（`calendar`）、精度（`precision`）；没有硬凑公历年月日？
- [ ] `precision: year` 时未填月/日；`certainty: exact` 只在完整合法公历日期使用？
- [ ] 地名保留原文（含旧县/乡/村/方言字）；今地名仅作候选且标待核？
- [ ] 没有把“南洋/金山/唐山”等泛称当具体地点？没有编造坐标？

## 4. 状态与证据

- [ ] `status` 与 `evidence_tier` 合理且不冲突：`verified` 必须 `strong_signal` + 多源独立 + 人工复核；`speculative` 不得 `corroborated`/`verified`？
- [ ] 没有因为“模板要求填满”而给未知字段填值？
- [ ] AI 生成的姓名/年份/地点/档号已删除或标未见来源？
- [ ] `reviewed_by`/人工复核仅在真实核对后记录？

## 5. 隐私与合规

- [ ] 在世者/未知状态者 `privacy.level` 不是 `public`（默认 `private`/`family`）；`privacy.living` 与 `living_status` 一致？
- [ ] 收养/过继/非婚生/健康/难民/政治/家庭纠纷等敏感内容 `sensitive: true` 且 `private`？
- [ ] 未写入真实证件号、手机号、邮箱、住址、DNA、健康、账号/密码？
- [ ] 公开示例/仓库中没有真实资料（只放虚构并标“虚构”）？

## 6. 工程检查

- [ ] 新建文件在正确文件夹，文件名以稳定 ID 开头，ID 未复用/未改旧 ID？
- [ ] `created`/`updated` 为 ISO 日期；`updated >= created`？
- [ ] 必填键齐全（`id`、`entity_type`、`title`、`status`、`evidence_tier`、`source_ids`、`privacy`、`created`、`updated` + 类型字段）？
- [ ] 运行 `scripts/validate-vault /path/to/my-vault` 无错误？

> 任意一项不确定 → 先保持 `lead` 或写进 `Open_Questions.md`，不要急着建“已核实祖先”。
