# Family Heritage 成果报告测试报告

- 生成方式：`scripts/generate-research-reports`（模块 `scripts/uRoot/research/report_writer.py`）在真实执行环境中实跑自动生成
- 产品版本：`0.0.1` · Vault 数据 Schema 版本：`1.0`
- 数据性质：全部测试人物、家庭、来源、档号与影像均为 **synthetic 虚构测试数据**，不含真实在世者个人信息
- 执行诚实声明：本地多 Agent 执行为确定性规则模拟（`local_deterministic_simulation`），未声称在线访问真实档案馆或调用外部商业大模型；线程并发重叠为真实时间片测量

规格：[spec/family-report-generation.md](../spec/family-report-generation.md)。代码：`heritage.py` 与 `pdf_report.py`。

## 1. A/B/C 三虚构家族三格式样本实测指标

以下样本均由 `run_all_e2e` 在本次生成报告时**重新生成**并落盘到 `reports/data/samples/`（可用浏览器直接离线打开 HTML 验证）：

| 案例 | 家族背景（虚构） | PDF 页数 | 导出在世可见人数 | 默认隐藏人数 | 隐藏在世者姓名零泄漏 | 离线自包含 HTML（无外部脚本/CDN） | GEDCOM 导出校验与在世排除 |
|---|---|---|---|---|---|---|---|
| A | A 中国传统宗族及族谱（含嗣子过继、同名人物、在世后代） | 7 | 5 | 1 | True | True | export_ok=True, living_excluded=True |
| B | B 瑞典历史教会记录与法院档案（含 Oskar 同名身份冲突与派生索引） | 6 | 4 | 1 | True | True | export_ok=True, living_excluded=True |
| C | C 跨国华人移民与北美档案（含台山—北美舱单、同罗马字异人） | 5 | 3 | 1 | True | True | export_ok=True, living_excluded=True |

## 2. 样本文件索引（仓库相对路径，已随代码入库）

- **Family A**：HTML `reports/data/samples/family-a/family-heritage.html` · Markdown `reports/data/samples/family-a/family-heritage.md` · PDF `reports/data/samples/family-a/family-heritage.pdf`（同目录另有 `*-text.txt` PDF 全文伴随文件）
- **Family B**：HTML `reports/data/samples/family-b/family-heritage.html` · Markdown `reports/data/samples/family-b/family-heritage.md` · PDF `reports/data/samples/family-b/family-heritage.pdf`（同目录另有 `*-text.txt` PDF 全文伴随文件）
- **Family C**：HTML `reports/data/samples/family-c/family-heritage.html` · Markdown `reports/data/samples/family-c/family-heritage.md` · PDF `reports/data/samples/family-c/family-heritage.pdf`（同目录另有 `*-text.txt` PDF 全文伴随文件）

汇总机读结果：[data/samples/e2e-results.json](data/samples/e2e-results.json)。

## 3. 隐私脱敏与认知诚实特性核验

- **字段级全文本脱敏**：默认只导出 `living_status == 'deceased'` 且 `privacy.living is False` 的人物；其余人物（含 `living` 与 `unknown`）一律隐藏，报告只显示隐藏人数。隐藏者的汉字原名、简体、繁体、primary 与长度足够的罗马字变体组成 `hidden_tokens`，对所有导出文本字段（人物卡、家族备注、命题、迁徙、传说、来源 `citation` 与标题）递归执行替换；被脱敏来源的 URL 置空，防止从链接参数反查姓名。生成前对 HTML、MD 与 PDF 文本行做硬断言，任何隐藏 token 残留都会抛错中止。
- **真实缺陷顺带修复**：测试发现原仓库 `scripts/uRoot/gedcom.py` 的 `export_gedcom` 在 `include_living=False` 时虽排除了在世者 `INDI` 记录，却无条件输出全部 `SOUR` 记录，导致含在世子女姓名的引文泄漏。现已在 `include_living=False` 时同步脱敏 `SOUR` 中的 `title/citation/call_number`（并清空涉敏 `url`），保持来源记录数量与 `SOUR` xref 不变，`test_gedcom.py` 原有测试全部通过。
- **非亲生与待考不混淆**：`jisi` 等 6 类非 `biological` 关系均显示 `RELATION_LABEL_ZH` 的明确非亲生标签与 `note`；GPS 为 `possible`/`unresolved`/未评级的关系在谱系与人物卡上标「待考」。
- **史实与传说分区**：`legends` 单独成节并明确标注为口述/传说，不混入已证生平；迁徙地点保留原始地名文本并声明未做在线地理编码。
- **离线自包含与点击溯源**：HTML 内联全部 CSS/JS/JSON 数据，采用事件委托处理 `data-pid`/`data-ev` 点击以显示人物详情与切换证据详情，无 `<script src=`、外部 `<link>` 或远程图片/字体请求。Markdown 版本不输出 `](` 链接以免跨目录移动断链。

## 4. 相关测试模块

- `scripts/tests/test_heritage_and_evals.py`：实跑 `3` 项（含 `demo-vault` 隐藏人物姓名在 HTML/MD/PDF 文本中零泄漏回归、36 评测全绿等）。
- `scripts/tests/test_e2e_families.py`：实跑 `2` 项（驱动 A/B/C 完整流程断言 `all_checks_passed`）。
