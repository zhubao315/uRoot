# 05 · 全球华人迁徙、侨批与移民档案来源计划

> 目标：把迁徙数据从地图线条升级为「人物 → 迁徙事件 → 出发地 → 港口 → 船舶 → 抵达地 → 原始名单 → 研究命题」的完整证据链。
> 红线：地图线路必须来自真实迁徙记录或明确标记为研究假设，不能凭空绘制；禁止公开在世者的完整个人移民信息、身份号码、家庭住址和敏感经历。

## 1. 重点区域

- 中国大陆原籍：广东、福建、海南、江西、浙江、山东。
- 港澳台：香港、澳门、台湾。
- 东南亚：新加坡、马来西亚、印尼、泰国、菲律宾、越南、柬埔寨。
- 北美与澳新：美国、加拿大、澳大利亚、新西兰。
- 欧洲与拉丁美洲。

## 2. 首批数据源与接入规则

| 数据源 | 重点内容 | 接入规则 |
|---|---|---|
| NARA Chinese Immigration Records / Catalog API | 1882–1943 排华法案、移民身份审查、船舶旅客名单、旧金山入境、华人商户与家庭关系、口供证词 | 需 API Key，默认每月 10,000 次；必须展示 **NARA 非背书声明**；不得影响目录性能 |
| Library of Congress Chronicling America | 华侨社团、商号、婚丧启事、讣告、移民新闻、港口船期 | 接入 OCR 批次索引、页 URL、报刊日期与 SHA-256；图像与 OCR 转载权逐来源核对 |
| 新加坡 NAS / NLB / NewspaperSG | 1831–2009 报纸、记录、文件、口述历史 | 仅关联目录、检索链接与引用；不复制受限全文 |
| CADAL 侨批及家书 | 汇款信件、寄/收件人关系、日期地点 | 先建目录与字段，取得具体数据集授权后再存全文 |
| Archives New Zealand Passenger Lists | 1838–1973 抵达旅客，>100 年记录可经 FamilySearch 查阅 | 早期名单不完整，1910 年前有收集缺口，须如实标注 |
| National Archives of Australia | 入境与移民档案 | 目录 + 外链，逐系列核验 |
| Library and Archives Canada | 人头税、铁路华工、移民记录 | 目录 + 外链，逐系列核验 |
| 香港政府档案处 | 华南商贸、移民、社团、人口、土地、港口 | 档案系列、档号、时间、地点、中英文名、访问限制与可引用范围做成可搜索目录 |
| 台湾记忆 | 日治户籍及相关文书、契约碑刻、老照片 | 索引与外链，逐件记录授权状态 |
| Open Archives / A2A | 民事登记结构化数据（212 个机构） | 统一人物/事件/关系/档案引用，逐机构区分开放范围 |

## 3. 迁徙数据模型

### 3.1 MigrationEvent

`migration_id`、`person_ref`、`original_name`、`romanized_name`、`name_language`、`origin_place_raw`、`destination_place_raw`、`historical_place_ref`、`departure_date`、`arrival_date`、`date_precision`、`vessel`、`port_of_departure`、`port_of_arrival`、`migration_reason`、`migration_category`、`family_refs`、`travel_companions`、`source_refs`、`evidence_refs`、`privacy_status`、`verification_status`。

支持：单个人物迁徙、家庭整体迁徙、同乡群体迁徙、战争与难民迁徙、返乡与二次迁徙、港口中转、船舶及航线。

### 3.2 Qiaopi Catalog（侨批专题）

`qiaopi_id`、`sender`、`recipient`、`sending_location`、`receiving_location`、`date`、`remittance_amount`、`currency`、`correspondence_type`、`document_id`、`original_transcription`、`normalized_transcription`、`source_institution`、`source_url`、`image_url`、`rights_status`。

- **原始货币金额和日期必须保留**，不得用现代值覆盖。
- 没有原文证据不得推测收件人身份或亲属关系。

## 4. 历史地名三层结构（与迁徙地图共用）

```
原始地名 Original Place     族谱或档案原文：福建泉州府同安县
历史地名 Historical Place   对应时代：泉州府 / 同安县 / 清代
现代地点 Modern Place       福建省厦门市同安区
```

每次映射必须记录：时间范围、行政层级、映射方式、来源、人工核验状态。**历史地名不能直接覆盖原始地名。** 参考 CHGIS/TGAZ（学术非商业）、GeoNames（CC BY）、Wikidata（CC0）。

## 5. 八个迁徙专题

1. 中国人下南洋；2. 美国华人移民；3. 加拿大华人迁徙；4. 澳大利亚华人金山移民；5. 新加坡华人社会；6. 港澳台历史迁徙；7. 海外华人侨批与家书；8. 战争、难民和跨境家庭迁徙。

## 6. 迁徙地图与隐私

- 关联链：历史地名 → 现代地名 → 港口 → 船舶 → 人物 → 家族支系；支持年代筛选、来源筛选、迁徙方向、多次迁徙路径、共同出发地、目的地社群、回乡路径、史料可信程度。
- 地图线路必须来自真实迁徙记录或明确标记为研究假设；`data/fixtures/synthetic/migration/` 样本仅作结构测试，标 `synthetic fictional 虚构`。
- 隐私：不公开在世者完整个人移民信息、身份号码、家庭住址与敏感经历；遵守馆藏开放条件、个人信息保护与社区伦理。

## 7. 实施边界

0.0.8 交付模型、Schema、登记表、纯虚构样本、专题索引与测试；实际 NARA/CADAL 等接入待 API Key 与授权审核。
