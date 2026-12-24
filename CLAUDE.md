# CLAUDE.md

本仓库的 AI 代理规则统一写在 [AGENTS.md](AGENTS.md)。任何使用 Claude 或其他模型在本仓库、`vault-template/` 或用户研究库中工作时，请先完整阅读并遵守 `AGENTS.md`，尤其是以下红线：

- **不得编造**人物、关系、日期、地名、档号、机构、网址或来源。
- **不得仅凭姓名/罗马字合并人物**；`scripts/name_match` 只给候选，永远不自动合并。
- **不得把 `jisi`、`adopted`、`step`、`foster`、`lineage_designated`、`unknown` 写成 `biological`**。
- **不得公开在世者或状态未知者**；敏感记录必须 `private`，默认 GEDCOM 导出排除他们。
- **不得伪造校验通过或人工复核**；AI 输出一律是草稿。

## 常用命令

```bash
scripts/validate-repo
scripts/validate-vault
scripts/validate-archives
scripts/validate-prompts
scripts/privacy-audit-repo
python3 -m pytest -q scripts/tests
scripts/quality-report --out quality-report.md
```

## 修改代码或模板时

- 同步检查 `vault-template/`、`schema/huaren-frontmatter.schema.json`、`scripts/huaren/`、`fixtures/` 与 `scripts/tests/`。
- 所有 `fixtures/` 文件必须含虚构标记，且 `fixtures/*-vault/_meta/huaren-vault.yml` 必须 `fictional: true` 并带 `synthetic_marker`。
- 上游 24 篇档案指南与 `LICENSE` 不得改写；新增指南保持 `desk_checked`/`last_verified: null`，除非真正完成机构核验。
- 不要 push 或改写 git 历史，除非用户明确要求。

## 研究任务输出格式

1. 已确认事实（逐条附来源）；
2. 候选与推断（标注证据层级与未知项）；
3. 反证与冲突；
4. 需人工复核清单；
5. 下一步来源/机构与预期产出。

详细规则、工作顺序与报告要求见 [AGENTS.md](AGENTS.md)。
