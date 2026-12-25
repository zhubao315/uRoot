# 更新日志 / CHANGELOG

本仓库遵循语义化版本；日期为 UTC 日期。所有 `fixtures/` 与 `examples/` 内容均为纯虚构示例。

## [Unreleased]

### 品牌统一为 uRoot 与本地可视化模块

- 项目品牌统一为 `uRoot`：Python 包 `scripts/uRoot/`、JSON Schema `schema/uRoot-frontmatter.schema.json`、模板与 fixtures 的 `_meta/uRoot-vault.yml`、fixtures 演示元数据同步迁移；所有必需校验与 pytest 保持通过。
- 移除 `UPSTREAM.md` 与 `spec/upstream_archives_sha256.txt` 外部基线文件；24 篇原有国际档案指南仍逐字节不改，完整性校验改为在 `scripts/uRoot/archives.py` 内嵌 SHA-256 表核对（与“不削弱校验规则”要求对齐），21 篇新增华人指南规则不变。
- 新增可选本地可视化模块 `apps/family-atlas`（Family Atlas MVP，React + Vite + TypeScript）：只读导入 GEDCOM 或 uRoot/Obsidian Vault frontmatter，浏览家族树、人物档案、来源、时间线与迁徙路线端点；不凭姓名合并人物、不补造事实、不做地图地理编码；IndexedDB 离线副本为未加密的用户主动确认选项，默认不上传、刷新即清除；提供独立 CI `family-atlas.yml`（仅本地构建产物，不入库 `dist/`）。

## [1.0.0] — 2026-12-24

### 首次发布：全球寻根研究工具箱

- 项目独立创建；保留 24 篇国际原有档案指南逐字节不变与 MIT `LICENSE` 原文，其余内容由本项目单独建立。
- 新增 21 篇中文优先档案指南：中国大陆 6 篇（综合档案、族谱、地方志、户籍/民事/公证、宗族祠堂侨乡社团、碑刻墓碑）、香港 1、澳门 1、台湾 1、海外华人总论 1、分国/区域 11 篇（新加坡、马来西亚、印度尼西亚、泰国、菲律宾、越南与柬埔寨、美国、加拿大、澳大利亚、欧洲、拉丁美洲与加勒比），总计 45 篇；重写 `archives/README.md` 为国际/中国/海外华人三入口。
- 新增 14 类实体的 Markdown/YAML 研究库模型与 `vault-template/`：人物、家庭、宗族、姓氏、族谱、地点、来源、文献、转录、迁徙、事件、查档请求、口述访谈、研究假设；稳定 ID、原始值/规范化值分离、证据三级、研究状态六级、七种子女关系类型与必要说明。
- 新增 JSON Schema、年号表、方言罗马字表、历史地名线索。
- 新增 21 个编号提示词（`prompts/00`–`20`，七字段：Goal / Metric / Direction / Verify / Guard / Iterations / Protocol）、21 张复核卡、4 个可复制用户模板。
- 新增 13 篇参考文献、10 个工作流、10 篇初学者指南与案例教程、7 份清单、3 个完整虚构验收案例（A 大陆宗族、B 新加坡海外华人、C 大陆—香港—台湾跨境）。
- 新增工具：`validate-repo`、`validate-vault`、`validate-archives`、`validate-prompts`、`privacy-audit-repo`、`calendar_convert`、`name_match`（永不自动合并）、`place_resolve`、`ocr_pipeline`（先人工复核的 OCR 草稿）、`gedcom_export` / `gedcom_validate`（7.0.18 与 5.5.1；默认排除在世/未知者；`PEDI OTHER`/`_HRRL` 保留非亲生关系）、`quality-report`。
- 新增虚构 fixtures：`minimal-vault`、`demo-vault`（覆盖全部 14 类实体、21 人）、`golden-runs`、OCR 样例页与验收说明。
- 新增 pytest 测试套件与 GitHub Actions：`validate.yml`（每次 push/PR 运行校验与测试）、`release.yml`（生成质量报告并发布）。
- 新增 `spec/00`–`07` 规格与 `spec/acceptance-report.md`（含档案保留情况、架构、路线图、校验结果与已知限制）。

### 已知限制

- 新增 21 篇档案指南全部为 `desk_checked`，`last_verified: null`；未逐馆实测在线检索、登录、预约、收费、复制许可与馆藏卷次。部分官方站点在测试环境不可达（DNS 失败、HTTP 403、超时），已在各指南 `## 最近核验` 中如实注明。
- 农历精确日期换算依赖可选 `lunardate`（1900 年以后）；未安装时只做年/月级保守换算并明确提示，不猜测日。
- OCR 流程默认使用 `mock` 后端用于可复现测试；`tesseract` 为可选外部依赖，中文古籍/族谱识别质量需人工逐页复核，输出仅为草稿。
- GEDCOM 导出为面向华人姓名与关系类型保留的实现，不保证与所有第三方族谱软件的私有扩展兼容；导出后仍应在目标软件中抽样检查。
- 本仓库不包含真实在世者资料或受限档案影像；任何真实研究使用均由使用者自行承担隐私、版权与合规责任。
