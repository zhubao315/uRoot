# 工作流：查档请求与跟进（Archive Request and Follow-up）

> 适用：向中国大陆、港澳台或海外档案馆/图书馆/宗亲会/研究中心发出现场或远程查档请求，并记录提交、回复、跟进与引用。  
> 相关：[档案指南总索引](../archives/README.md)、[提示词 11](../prompts/11-archive-request-followup.md)、[复核卡 11](../review-cards/11-archive-request-followup.md)、[查档请求清单](../checklists/archive-request.md)、[档案维护](../reference/archive-maintenance.md)

## 输入

- 目标问题（具体到可检索：人名/字号/拼音变体、年代范围、地点旧称、资料类型、可能档号/全宗/卷宗）。
- 对应指南（选定机构与入口，核对 `verification_status`、`## 最近核验`、费用/账号/远程规定）。
- 请求者身份/关系说明（是否需要亲属关系证明；勿在请求中附带无关敏感资料）。
- 你已查过的目录/索引与阴性结果。

## 步骤

1. **先自查目录与指南**：
   - 打开 [archives/README.md](../archives/README.md) 选对指南（如 [大陆综合档案](../archives/chinese/mainland/01-archives.md)、[族谱馆藏](../archives/chinese/mainland/02-jiapu.md)、[香港](../archives/chinese/hong-kong/archives.md)、[台湾](../archives/chinese/taiwan/archives.md) 或侨居地篇）。
   - 从官方入口核对：当前目录是否 online、开放年份、是否需账号/预约/收费、是否接受远程/邮件/委托、需要哪些材料。指南中的费用/账号等只作类型说明（`desk_checked`），以机构最新公开说明或人工答复为准。
2. **写清检索目标**：在 `archive-requests/` 建 `REQ0001`（`request_state: draft`、`institution`、`question`、`channel`、`records_searched`、`target_place`、`target_person_ids`）。问题具体但不过窄：
   - 姓名：中文原名 + 字号 + 方言罗马字（注明可能范围）；
   - 年代：原文日期 + 换算范围（如 1938 年前后 3 年）；
   - 地点：历史地名 + 今可能地名（注明待核）；
   - 资料：例如“1937–1940 年新加坡入境登记索引中 Tan Kim Bok（可能汉字陈金木）条目；如无，请告知覆盖范围/缺卷情况”。
3. **起草请求（可 AI 辅助）**：用 [提示词 11](../prompts/11-archive-request-followup.md) 起草请求信/邮件/申请要点（中文或英文/当地语言视机构而定）。要求：礼貌简洁、事实准确、不编造档号/亲属关系/授权、写清愿意承担合理费用并询问预估、附回邮/授权说明占位（由人填真实联系方式，不写入公开记录）。按 [复核卡 11](../review-cards/11-archive-request-followup.md) 自检。
4. **人工核对与发送**：
   - 在机构官方页核对收件渠道/表单/地址/预约要求；不凭 AI 提供的联系邮箱/电话直接发送。
   - 移除在世者敏感信息、证件号、健康等非必要内容；涉及在世者需本人同意。
   - 真实发出后，在 `REQ` 记 `channel`、`submitted_date`、`request_state: submitted`；保存发出的全文副本（私有）。
5. **跟进**：记录 `acknowledged`（收到回执）、`follow_up_date` 与后续沟通；超过合理时间礼貌询问一次，再过一段时间询问是否能转介或确认无法查找。不要在多个机构间重复相同请求而不说明。
6. **收到回复**：在 `archive-requests/` 记 `response_date`、`response_summary`、`request_state: answered`（或 `rejected`/`closed`）；把获取的目录条目/复制件/新来源登记为 `source`（类型、引用、馆藏/档号、访问日期、许可/复制限制）。**不得把回复摘要写成比机构原文更强或更确定。**
7. **引用与隐私**：按 [来源引用格式](../reference/source-citation-zh.md) 写中文引用；复制件若含在世者/敏感信息放 `private`，不公开。
8. **闭环**：如请求帮助确认了某假设，更新 `hypothesis` 的支持/反证与 `decision`；如未找到，保留阴性记录并写清覆盖范围/缺口；在 `Research_Log.md` 记录日期与下一步。

## 人工复核检查点

- [ ] 机构名称、入口、渠道、规则是否从官方页核对过（不是 AI 或旧指南单一信息）？
- [ ] 请求中姓名/字号/拼音/年代/地点是否准确且不夸大？
- [ ] 是否避免了编造档号、关系、授权或紧急理由？
- [ ] 是否移除无关敏感信息（在世者/健康/证件号）？
- [ ] 发出的内容与真实回复是否完整留档，`response_summary` 是否忠实原文？
- [ ] 新获取的复制件/来源是否有许可与引用？
- [ ] 是否更新 `request_state`/日期/跟进，而非长期停在 `draft`/`submitted`？

## 输出

- 持续更新的 `archive_request`（状态、日期、回复摘要、跟进）。
- 发出的请求副本与机构回复（私有存储）。
- 新增 `source`/`document`（如有复制件）与假设更新。
- 阴性结果记录与下一步（换机构/换关键词/需现场/需委托）。

## 禁止事项

- 不编造机构邮箱、电话、账号、费用、档号、回复或“馆方确认”。
- 不绕过机构申请/预约/付费/隐私规则或冒用身份/亲属关系。
- 不向机构发送与查询无关的敏感个人信息。
- 不把机构“无法确认是否有相关馆藏”写成“确认没有”或“确认有”。
- 不公开受限复制件或含在世者信息的档案影像。
