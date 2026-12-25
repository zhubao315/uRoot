# Family Heritage 家族成果报告生成规格（0.0.1）

- 代码：`scripts/uRoot/research/heritage.py`（`build_heritage_report`）、`pdf_report.py`（`build_pdf`）
- 关联：[gps-evidence-framework.md](gps-evidence-framework.md)、[agentic-research-architecture.md](agentic-research-architecture.md)、[upstream-integration-plan.md](upstream-integration-plan.md)

## 1. 三种交付格式与完全离线原则

Family Heritage 是六层架构的第 06 层（Family Heritage Deliverables），把证据审计过的研究转化为家人可读、可长期保存的成果。`build_heritage_report(vault_path, out_dir, title=None, claims=None, relationships=None, legends=None, excerpts=None, include_living=False)` 在写出前先调用 `validate_vault(vault_path)`，若主库本身不合规立即拒绝生成。

一次调用同时产出三份同名不同后缀的成果（外加 PDF 全文伴随文本）：

- **离线独立 HTML（`.html`）**：单文件自包含，所有 CSS、JavaScript、家族数据与证据数据全部内联。文件内不得出现 `<script src=`、外部 `<link `、`<link href="http...`、`<img src="http`、远程字体或任何在线 API 调用——断网双击即可浏览，不依赖任何外部服务器或 CDN。交互使用事件委托（`data-pid` / `data-ev` 属性配合统一的 `addEventListener('click', ...)` 与 `showPerson` / `toggleEv`），避免多层引号转义导致的脚本语法错误。
- **Markdown（`.md`）**：纯文本家族志，不嵌入相对/外部 Markdown 链接 `](...)`（避免跨设备移动后链接断裂或触发主库路径引用），改用编号脚注与证据索引说明。
- **PDF（`.pdf`）**：基于 Pillow 内置 PDF encoder 生成多页 A4 文档（150 dpi 像素页 + Noto Serif/Sans CJK 字体渲染中文，按像素宽度自动换行分页，非手画单行文字框），保证中文可嵌入显示且页数充足。由于像素渲染的 PDF 内文字不可直接文本抽取，同步输出 `<stem>-text.txt` 全文伴随文件，供自动化测试与全文检索核对尾部章节确实未在分页时丢失。

## 2. 必备内容章节

报告覆盖十类信息与边界声明：

1. **封面与研究边界**：家族标题、生成说明、虚构/研究性质声明、在世者隐藏人数（只给数字 `hidden_count`，绝不给在世者姓名或名单）。
2. **家族关系概览与谱系**：按家庭（`families`）列出伴侣与子女关系，标明关系类型 `relation_type` 与 `RELATION_LABEL_ZH` 中文标签。
3. **人物生平与证据脚注**：每位导出人物一张「人物档案卡」（原始名、规范名、生卒日期原始值与公历参考值及精度说明、性别、关联命题 GPS 等级、生平事实引用），日期绝不只显示换算后的公历而丢弃农历/年号/民国 `raw` 原值。
4. **迁徙脉络**：列出 `migrations` 的起点 `from_place`、终点 `to_place`、日期与涉及人物。**明确注明迁徙地点仅按原始地名文本展示，未做在线地理编码、不绘制虚构经纬度轨迹**。
5. **照片与文献摘录（Excerpts）**：展示传入的 `excerpts`（来源标题、精确位置 `locator`、摘录文字、转录复核状态），未人工复核或含 `[?]` 的摘录明示为草稿。
6. **证据脚注与来源索引**：列出引用来源 `source_id`、题名/引文、馆藏 `repository`、定位 `locator`、原件层级 `originality`、核验状态与 SHA-256（若有）。用户点击人物卡上的证据编号或按钮可在页面内定位到对应证据详情。
7. **研究限制（Limitations）**：如实列出未检索档案类别、来源核验缺口、未做地理编码、未做外部机构在线实测等限制。
8. **史实与家族传说区分（Legends）**：传入的 `legends` 单独放在「家族口述与传说（非已证史实）」独立章节，醒目标注传说/口述属性，绝不与已证生平混排在同一段落里冒充事实。
9. **待考关系标注**：非亲生关系（`adopted`、`step`、`foster`、`jisi`、`lineage_designated`）一律显示 `RELATION_LABEL_ZH` 的「非亲生」标签及 `note`；`relation_type == "unknown"` 显示「关系待考」；GPS 等级为 `possible`、`unresolved` 或未评级的亲子关系/亲属关系额外标注「待考」，绝不把 `possible` 渲染成板上钉钉的血缘。
10. **点击人物与证据溯源**：HTML 内嵌 JSON `data_payload` 含人物视图与证据详情；点击谱系节点或人物名切换显示其命题列表、GPS 标签（`GPS_LABELS_ZH`）、引用来源 ID 与定位，实现「从人查到命题、从命题查到证据定位」的闭环。

## 3. 在世者隐私保护：字段级全文本脱敏

默认 `include_living=False` 时，仅导出同时满足 `living_status == "deceased"` 且 `privacy.living is False` 的人物。`living_status == "living"` 或 `"unknown"` 者一律隐藏。

仅靠「不遍历在世人物节点」是不够的——在世者姓名可能出现在**父母的子女备注、兄弟姐妹的传记说明、家族迁徙描述或来源 `citation` 引文**里（`demo-vault` 的 `families/*.md` 正文与 `SRC0007` 引文就曾暴露此类风险）。为此 `heritage.py` 实施两层防护：

1. **`hidden_tokens` 集合**：收集所有被隐藏人物的 `name.raw/primary/simplified/traditional`（长度 ≥2 字符）与 `name.variants[].text`（长度 ≥3 字符），按长度降序排列（优先替换长串避免子串残留）。
2. **`redact_living_text` 递归脱敏器**：对字符串把每个 `hidden_token` 替换为 `【在世者信息已隐藏】`；对 list 与 dict 递归处理。在组装导出对象时，`person_views`、`data_payload`、来源索引、脚注、命题文本、传说文本与迁徙文本全部经过该函数处理；若某来源记录本身因包含在世者信息而被脱敏，其 `url` 同时置 `None`，防止从 URL 参数反推出姓名。
3. **写出前硬断言与终审**：生成 `md_text`、`html` 与 PDF 行文本后，断言所有 `hidden_tokens` 均不出现在导出文本中；人物展示列表与 `children` 反向链接中也不包含隐藏人物 ID。E20 评测与单元测试同时检查 `gedcom.py` 的 `export_gedcom(..., include_living=False)` 对来源引文做了同等脱敏（见 `scripts/tests/test_docintel.py`）。

若用户显式传 `include_living=True`，仅在其本机私有用途下生效，并仍遵守主库 `validate_vault` 的非 deceased 不能 `privacy.level: public` 约束；报告头部会醒目标注含在世者、不得公开分发。

## 4. PDF 引擎实现说明（`pdf_report.py`）

远端与 CI 默认不强制安装 reportlab/fpdf，因此 `build_pdf(pages, out_path, title=..., footer_note=...)` 使用 Pillow（`PIL.Image`、`ImageDraw`、`ImageFont`）绘制 1240×1754 左右的 A4 位图页并保存为多页 PDF：

- 字体按候选列表回退查找系统中文字体（优先 `/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc` 与 Noto Sans CJK，Windows/macOS 路径作为后备），找不到时回退 Pillow 默认字体并记录告警；
- 自动换行按字符实际渲染宽度逐字累加测量（对中英文混排均有效），超页高自动新开一页，页脚写入页码与 `footer_note`；
- 输出后用 `re.findall(rb"/Type\s*/Page\b", raw_bytes)` 统计 PDF 二进制中的页对象数返回 `page_count`，确保返回页数是实测二进制结构而非估算值。

## 5. 样本与实测位置

A/B/C 三虚构家族的 Heritage 实测样本随代码仓库保存在 `reports/data/samples/family-a/`、`family-b/`、`family-c/`（各含 HTML/MD/PDF/TXT），汇总统计写入 `reports/data/samples/e2e-results.json`。实测报告见 `reports/family-heritage-report-test.md`；单元测试见 `scripts/tests/test_heritage_and_evals.py` 与 `test_e2e_families.py`。
