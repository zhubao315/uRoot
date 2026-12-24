# 贡献指南 / CONTRIBUTING

感谢你愿意改进 `huaren-roots`。本仓库的核心目标是**可复核、诚实、隐私优先**的华人寻根工具；我们欢迎档案指南、方言/地名资料、提示词、翻译、校验规则、测试与文档改进。

## 开始之前

1. 阅读 [AGENTS.md](AGENTS.md)（同样适用于人类贡献者）、[spec/01_scope_and_principles.md](spec/01_scope_and_principles.md) 与 [spec/06_privacy_safety_and_ethics.md](spec/06_privacy_safety_and_ethics.md)。
2. 安装：Python 3.11+（本项目在 Python 3.14 上验证）、PyYAML、pytest；不需要 Node.js 或 Ruby。可选安装 `lunardate` 用于农历精确日期换算（仅 1900 年以后）。
3. 运行基线校验：

```bash
scripts/validate-repo
scripts/validate-vault
scripts/validate-archives
scripts/validate-prompts
scripts/privacy-audit-repo
python3 -m pytest -q scripts/tests
```

## 可以贡献什么

- **新增/修订华人档案指南**（`archives/chinese/`、`archives/diaspora/`）：必须覆盖 `scripts/huaren/archives.py` 规定的 19 个二级标题；提供 `official_domains` 且在正文出现对应 URL；诚实填写 `verification_status`、`last_checked`、`last_verified` 与 `verification_note`。只有真正在线或实地核验后才可标 `verified` 并填 `last_verified`。
- **修订上游同步**：上游 24 篇指南与 `LICENSE` 默认不得改写；如确需同步上游更新，必须单独说明、更新 `spec/upstream_archives_sha256.txt` 与 `UPSTREAM.md`，并经维护者审查。
- **数据表**：`data/calendar/era-years.yml`、`data/names/dialect-romanizations.yml`、`data/places/historical-places.yml` 的增补必须附来源或明确标注为“仅检索线索、非鉴定结论”。
- **提示词/复核卡/模板**：保持 21 个编号与七字段；同步更新对应复核卡与 `prompts/README.md`。新增用户模板须含 `{{占位符}}`、`不得编造`、`人工复核` 与可复制代码块。
- **脚本与测试**：任何行为变化必须有测试；不得削弱校验规则来迁就数据。
- **文档**：中文优先；术语与现有文档一致；修正错误链接与不清表述同样有价值。

## 禁止事项

- 不得提交真实在世者个人资料、联系方式、证件号、DNA/健康信息、未获同意的口述全文或受限档案影像。
- 不得在 `fixtures/`、`examples/` 中写真实人物、家族或真实档案号冒充示例；必须纯虚构并带虚构标记。
- 不得编造机构、网址、档号、费用或馆藏；不得把 AI 生成内容当来源。
- 不得提交邮箱地址、手机号、访问令牌或含用户名的绝对路径；隐私审计会拦截并在 CI 失败。
- 不得改写上游 24 篇指南或 `LICENSE`；不得使用 `git push --force` 改写公共历史。

## 提交流程

1. Fork 并从 `main` 建分支。
2. 做最小、聚焦的修改；新文件遵循现有目录、命名与 frontmatter 约定。
3. 所有 `fixtures/` 文件包含虚构标记；如新增 fixture 库，在 `fixtures/<name>/_meta/huaren-vault.yml` 设置 `fictional: true` 与 `synthetic_marker`。
4. 运行全部校验与测试；如果某官方网站在你的环境不可达，在指南的 `## 最近核验` 中如实记录，不要写成“已验证”。
5. 在 PR 描述中写明：改了什么、为什么、如何验证、仍有哪些限制。涉及隐私、数据模型或 GEDCOM 关系语义的改动，请额外说明兼容性与迁移方式。

## 提交信息与版本

- 提交信息用祈使句概述变更与原因。
- 不要求每次 PR 更新 `CHANGELOG.md`；维护者在发布时汇总。破坏性数据模型或 GEDCOM 语义变化需在 PR 中标注并更新 `spec/`。

## 行为准则

- 尊重不同方言、地区、宗族与家庭叙事；不把某一种“标准”强加给用户。
- 对殖民、排华、难民、契约劳工、收养/过继等敏感历史，使用准确、去污名化的语言。
- 不协助人肉、骚扰、身份欺诈或绕过档案访问限制。
- 对新手保持耐心；很多家庭第一次接触族谱与档案。

## 安全问题与隐私报告

如发现仓库中意外包含真实个人资料、秘密令牌或可被滥用的隐私缺陷，请不要在公开 issue 中粘贴具体内容；仅说明影响范围与复现条件，联系维护者私下处理。`zhubao315/huaren-roots` 为本仓库维护地址。
