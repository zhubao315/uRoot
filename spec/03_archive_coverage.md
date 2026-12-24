# 03 · 档案覆盖 / Archive Coverage

- 状态：v1.0（新增 21 篇均为 `desk_checked`，`last_verified: null`）
- 相关：[archives/README.md](../archives/README.md)、[spec/upstream_archives_sha256.txt](upstream_archives_sha256.txt)、[reference/archive-maintenance.md](../reference/archive-maintenance.md)

## 总览

| 类别 | 篇数 | 状态 | 说明 |
|---|---:|---|---|
| 上游国际指南 | 24 | 逐字节保留 | 来自 `mattprusak/autoresearch-genealogy`，哈希基线见 `spec/upstream_archives_sha256.txt` |
| 新增中国大陆指南 | 6 | desk_checked | 综合档案、族谱、地方志、户籍/民事/公证、宗族祠堂侨乡社团、碑刻墓碑 |
| 新增港澳台指南 | 3 | desk_checked | 香港、澳门、台湾 |
| 新增海外华人指南 | 12 | desk_checked | 总论 + 新加坡、马来西亚、印度尼西亚、泰国、菲律宾、越南与柬埔寨、美国、加拿大、澳大利亚、欧洲、拉丁美洲与加勒比 |
| **合计** | **45** | | 新增 21 篇通过结构、域名、URL 与字数校验；`verified_new=0` 是诚实状态，不是失败 |

## 上游 24 篇（保留原路径与原文）

- **欧洲（14）**：`ireland.md`、`england-wales.md`、`scotland.md`、`france.md`、`italy.md`、`spain-portugal.md`、`germany.md`、`netherlands.md`、`austria.md`、`hungary.md`、`norway.md`、`sweden.md`、`poland.md`、`russia-ukraine.md`
- **美洲（8）**：`usa-colonial.md`、`usa-immigration.md`、`usa-census.md`、`usa-vital-records.md`、`usa-military.md`、`african-american.md`、`canada.md`、`mexico-latin-america.md`
- **大洋洲与跨国（2）**：`australia-nz.md`、`jewish-genealogy.md`

这些指南保持上游原有语言、结构与核验口径，本仓库不改写、不重新保证其时效性。`archives/README.md` 已重写为三入口索引，但不属于 24 篇保留指南。

## 新增 21 篇明细

### 中国大陆（`archives/chinese/mainland/`，6 篇）

| 文件 | 范围与重点 |
|---|---|
| `01-archives.md` | 国家、省、市、县综合档案馆；民国政务/内务/民政/侨务/司法档案；开放与查档规则 |
| `02-jiapu.md` | 国家图书馆、上海图书馆、省级图书馆、高校、档案馆、宗亲会与商业平台；族谱目录、复制与版权 |
| `03-gazetteers.md` | 旧志、新方志、地名志、专业志、地图；沿革与地名核对 |
| `04-household-civil-records.md` | 保甲户籍、建国后户籍、出生/死亡/婚姻、收养、侨房、公证与证明申请 |
| `05-clans-ancestral-halls.md` | 祠堂、祖墓、族产、宗亲会、侨联、侨刊、寻根社团与联络 |
| `06-epigraphy-tombstones.md` | 墓碑、墓志、祠堂碑、摩崖石刻、拓片与图书馆藏拓本 |

### 港澳台（`archives/chinese/`，3 篇）

| 文件 | 范围与重点 |
|---|---|
| `hong-kong/archives.md` | 政府档案处、公共图书馆、历史档案与报刊、入境事务、生死婚姻登记、华团与宗亲会 |
| `macau/archives.md` | 澳门档案馆、公共图书馆、登记与民事记录、慈善社团、葡文与中文报刊 |
| `taiwan/archives.md` | 档案管理局、国史馆、台史所、文献馆、日治户籍与保甲、户政、族谱与报刊 |

### 海外华人（`archives/diaspora/`，12 篇）

| 文件 | 范围与重点 |
|---|---|
| `chinese-diaspora-research.md` | 跨国寻根方法、两端证据类型、姓名变体、陷阱与伦理 |
| `singapore.md` | 国家档案馆、NLB、NewspaperSG、ICA、宗乡会馆、华校、口述史 |
| `malaysia.md` | 国家档案馆、PNM、JPN、华团、华校、义山与社团 |
| `indonesia.md` | ANRI、Perpusnas、Dukcapil、Imigrasi、Kemlu、荷兰殖民档案、华人社团与义山 |
| `thailand.md` | 国家档案馆、国家图书馆、内政部、统计局、外交部、会馆、寺庙、泰文/潮州姓名 |
| `philippines.md` | 殖民档案、教会登记、PSA、华社、义山与华文报刊 |
| `vietnam-cambodia.md` | 法属印度支那档案、会馆、战争与难民离散记录 |
| `united-states-chinese.md` | NARA、排华案件、天使岛、归化、人口普查、华社与墓园 |
| `canada-chinese.md` | LAC、人头税与 C.I. 记录、省登记、华社与口述史 |
| `australia-chinese.md` | NAA、Trove、白澳政策、州档案、AWM 与华社 |
| `europe-chinese.md` | 海员、一战中国劳工团、归化、市政档案与华社 |
| `latin-america-chinese.md` | 契约华工、教会与公证、移民、华社与墓园 |

## 新增指南的 19 个必需章

每篇新增指南必须依次包含以下 19 个二级标题（由 `scripts/huaren/archives.py` 校验）：

1. 区域与范围
2. 主要机构与馆藏
3. 官方入口与网址
4. 检索入口与关键词
5. 可查字段
6. 年代覆盖
7. 语言
8. 费用
9. 账号需求
10. 影像获取
11. 远程、到馆与人工代办
12. 历史背景
13. 中文姓名检索要点
14. 姓名异体与罗马字
15. 推荐研究流程
16. 替代与兜底路径
17. 引用格式
18. 隐私与限制
19. 最近核验

## Frontmatter 规则

新增指南使用：

```yaml
title: ...
region: ...
scope: ...
guide_type: chinese_archive_guide
languages: [zh-Hans, zh-Hant, ...]     # 非空
verification_status: desk_checked      # 或 needs_verification / verified
last_checked: 2026-12-24               # 最近桌面核对日期
last_verified: null                    # 未完成实际核验必须为 null
official_domains: [domain1, domain2]   # 每个域名须在正文 URL 中出现
verification_note: ...                 # 核验声明，说明核对与未核对内容
```

校验器额外要求：正文 ≥ 1800 字符；至少 2 个 `http(s)` URL；`official_domains` 中每个字符串都在正文出现；不得出现 `example.com`、`localhost`、`invalid` 等占位主机；`verified` 时必须有 `last_verified`，否则错误。

## 核验状态定义

| 状态 | 含义 | `last_verified` |
|---|---|---|
| `verified` | 已实际访问入口并核对检索/开放/收费/复制等规则（记录日期） | 必填日期 |
| `desk_checked` | 已桌面核对官方域名与公开入口，未逐馆实测服务与馆藏 | `null` |
| `needs_verification` | 入口不稳、信息过期或关键事实待确认 | `null` |

v1.0 的 21 篇全部为 `desk_checked`，`verified_new=0`。这是诚实的起点，不是完成时的“已在每个档案馆实测”。

## 测试环境的可达性记录（诚实披露）

2026-12-24 在构建环境用只读 HTTP 探测（curl，8 秒超时，跟随重定向）观察到的结果，仅代表当时当地网络，不等于机构站点永久不可用：

- 可达/有响应（HTTP 200/301/302/403 等）：`nlt.go.th`、`mfaic.gov.kh`、`chinhphu.vn`、`nlv.gov.vn`、`agn.gob.pe`、`gov.br/arquivonacional/pt-br`、`nationalarchives.gov.uk`、`bundesarchiv.de`、`archives-nationales.culture.gouv.fr`、`francearchives.gouv.fr`、`homeaffairs.gov.au` 等。
- 返回 403（bot/地域限制可能）：`nationalarchives.gov.ph`、`awm.gov.au`、`archivesportaleurope.net`、`gob.mx/agn`、`pnm.gov.my`、`jiapu.library.sh.cn`（HTTP 412）等。
- 连接失败/超时/无响应：`nationaalarchief.nl`、`nat.go.th`、`moi.gov.kh`、`nac.gov.kh`、`library-archives.canada.ca`、`naa.gov.au`、`archivonacional.gob.cl`、`moj.gov.vn`、`archives.gov.vn`、`mcc.gov.kh` 等。
- DNS 失败/旧域名：`nac.go.th`（改用 `nat.go.th` 线索）、`nlc.gov.cn`（改用 `nlc.cn`）、`mmis.hkpl.gov.hk`（改用 `sls.hkpl.gov.hk`）等。
- 测试中不可达的站点在各指南 `## 最近核验` 与 `verification_note` 中单独说明；指南只把它们作为官方域名线索，不声称可访问或可检索。

## 已知覆盖缺口与后续优先级

1. **地方馆藏层面**：省级以下档案馆、县图书馆、宗亲会特藏与侨刊多无稳定在线目录，需依靠地方指南、电话/邮件与实地查档；后续可增加省级细分指南。
2. **非英语/非中文档案**：荷兰殖民、法属印度支那、西班牙殖民、葡属澳门与葡语/西语拉美档案的阅读门槛高；后续补充古文书词汇表与双语检索词。
3. **日治台湾、日据与战后过渡期**：户籍与保甲记录的开放范围、复印规则与个人资料限制需要逐馆核实。
4. **难民与离散档案**：1970–90 年代印支难民、香港/东南亚难民营与欧美安置档案涉及高度敏感资料；需要与隐私、口述伦理一起扩展。
5. **原住民/托雷斯海峡岛民与混血社群档案**：须遵守社区数据主权与协议；相关指南已提示但不代替社区主导的研究规范。
6. **上游指南的过时链接**：按 `UPSTREAM.md` 的同步策略处理，不改写原文；如确需修正，走哈希清单更新流程。
7. **新的海外社群**：非洲、中东、中亚、南亚、太平洋岛国华人社群尚未单独成篇；后续可按同样 19 章规范扩展。

## 维护检查清单

- 每次修订新增指南：更新 `last_checked`，重写 `## 最近核验` 与 `verification_note`，运行 `scripts/validate-archives`。
- 只有真正完成核验后才把 `verification_status` 改为 `verified` 并填 `last_verified`；不得为通过校验或“看起来完整”而升级。
- 不在指南中出现编造的价格、邮件、电话、档号或馆藏；费用只描述收费类型与确认方式。
- 新增指南时同步更新 `archives/README.md`、`spec/03_archive_coverage.md`、`spec/acceptance-report.md` 的质量统计与测试。
