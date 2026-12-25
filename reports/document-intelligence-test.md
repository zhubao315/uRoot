# Document Intelligence（文献智能与中文专项）测试报告

- 生成方式：`scripts/generate-research-reports`（模块 `scripts/uRoot/research/report_writer.py`）在真实执行环境中实跑自动生成
- 产品版本：`0.0.1` · Vault 数据 Schema 版本：`1.0`
- 数据性质：全部测试人物、家庭、来源、档号与影像均为 **synthetic 虚构测试数据**，不含真实在世者个人信息
- 执行诚实声明：本地多 Agent 执行为确定性规则模拟（`local_deterministic_simulation`），未声称在线访问真实档案馆或调用外部商业大模型；线程并发重叠为真实时间片测量

代码模块：`scripts/uRoot/research/docintel.py` 与 `pdf_report.py`。实测探针原始记录：[data/docintel-probes.json](data/docintel-probes.json)。相关单测：`scripts/tests/test_docintel.py`（实跑 6 项，全绿：`True`）。

## 1. 哈希、证据裁剪、接触表与扫描日志实测

| 工具 | 实测结果 |
|---|---|
| `hash_artifact` / `verify_artifact` | 生成 PNG 实测 sha256 长度 `64`，大小 `9611` 字节，二次校验返回 `True` |
| `evidence_crop` | 裁剪框 `[20, 20, 420, 160]`，裁剪后源图 sha256 保持不变 `True`，`source_preserved=True`；传入错误期望哈希拒绝裁剪 `True` |
| `scan_montage` | 合成 2 页扫描图生成接触表，`item_count=2`，画布 `[688, 466]` px，清单记录每张源图独立 sha256 |
| `scan_log_update` | 同一 `(artifact_id, locator)` 首次插入 `updated=False`，复核后更新 `updated=True` 且总条目仍为 `1`（去重更新而非重复堆行），同步写 CSV |
| `register_search` | 繁体查询「錦燦」命中简体引文「陈锦灿族谱卷三」条数 `1` |

## 2. 中文九层分离与人工复核门禁

- 九层规范键（9 个）：`artifact, interpretation, locator, raw_text, region, romanization, script, sha256, translation`（此外记录附 `review_status`、`vault_status`、`transcription_sha256` 与 `sha256` 图文绑定哈希）。
- 有原图路径 + 无 `[?]` + 有复核人：`review_status = reviewed`。
- 原文含 `[?]`：`review_status = draft`、`vault_status = lead`、`low_confidence_count = 1` —— 强制降级草稿与线索，不污染正式库。
- 未提供原图路径（只给纯文本）：即便填了复核人，`review_status = draft` 并附「未绑定原图文件路径」警告。

## 3. 中文 HTR 检索 vs 拉丁模糊检索实测

| 场景 | 实测命中 | 匹配方式 / fuzzy_used |
|---|---|---|
| 简体查「陈文灿」匹配原文精确字串 | `1` | `matched_by=exact_raw`，`fuzzy_used=False` |
| 简体「陈文灿」跨繁体「陳錦燦」归一命中（测试样本含异体上下文） | `0` | `[]`（简繁/异体归一，非编辑距离） |
| 简体「陈文灿」搜「陈文武」（形近/同姓不同名干扰项） | `0` | 汉字**不做**拉丁式模糊替换，`fuzzy_used=False`，0 命中证明不误配 |
| 拉丁「Bergstrom」搜含变音 `Bergström` 与近拼 `Borgstron` | `1` | `['latin_exact_folded']`（NFKD 去变音 + 有界 ≤1 编辑距离） |
| 竖排右起阅读顺序（三列乱序坐标输入） | `['三', '二', '右', '中', '左', '一']` | `vertical_order_sort` 按列中心 x 从右到左、列内 y 从上到下排序 |

## 4. 查档函草稿、PDF 与 GEDCOM 实测

- `archive_request_draft`（中文）：`status=draft_only`，`draft_only=True`，`not_sent=True`，`call_number_invented=False`，档号保留人工核实占位 `True`，需人工接管环节（验证码、登录、付费、点发送）共 `4` 项；英文版同样 `not_sent=True`，且正文不含虚构邮箱地址。
- `build_pdf`：返回 `page_count=4`，PDF 二进制正则实测 `/Type /Page` 对象数 `4` 页，随附 `*-text.txt` 包含最后一页尾部标记 `True`（证明分页未丢内容）。
- `gedcom_check`：对 `demo-vault` 实际导出的 GEDCOM 7.0.18 校验结果 `valid=True`，工具返回 `True`。另已修复 `gedcom.py` 默认导出时来源引文含在世者姓名未脱敏的问题（回归测试在 `test_docintel.py` 中通过）。
