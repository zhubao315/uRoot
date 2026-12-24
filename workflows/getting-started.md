# 工作流：开始使用（Getting Started）

> 适用：第一次使用本工具箱，想在一周内把研究方向、隐私边界与第一批来源建立起来。  
> 预计时间：30–60 分钟搭好库，第一周逐步完成口述与来源登记。  
> 相关：[START_HERE.md](../START_HERE.md)、[第一周清单](../checklists/first-week.md)、[提示词 00](../prompts/00-start-research.md)、[复核卡 00](../review-cards/00-start-research.md)

## 输入

- 你已知的少量信息：祖籍省/县/村（哪怕只是“福建同安”）、长辈称呼、方言群、大致出洋年代、旧证件/族谱/墓碑照片（如有）。
- 一台电脑（Windows/macOS/Linux 均可）；可选 Obsidian（也可不用，见 [无 Obsidian 设置](../guides/no-obsidian-setup.md)）。
- 一位可联系的家族长辈（不必须立刻访谈）。

## 步骤

1. **复制模板库**：复制 `vault-template/` 到自己的目录（**不要**直接修改仓库里的 `vault-template/` 或 `fixtures/`）。改一个库名与 `_meta/huaren-vault.yml` 的 `title`；真实资料保持 `fictional: false`、`synthetic_marker: ""`。详见 [vault-template/README.md](../vault-template/README.md)。
2. **明确隐私边界**：把在世者、敏感关系、未同意公开的口述默认设为 `private`；决定哪些内容只家庭共享。读 [隐私与在世者](../reference/privacy-and-living-persons.md)。
3. **写下 3 个可回答问题**：在 `Open_Questions.md` 写最多 3 个可被证据回答的问题（例：“陈金木约 1938 年从同安樟溪去新加坡，是否对应 Tan Kim Bok？”而不是“我家族全部历史”）。
4. **用提示词 00 起草首周计划**：
   - 复制 [prompts/00-start-research.md](../prompts/00-start-research.md) 的提示词与你的已知信息（去标识化；不粘贴在世者敏感信息）给 AI；或直接参照其 Protocol 自己做。
   - 用 [review-cards/00-start-research.md](../review-cards/00-start-research.md) 检查输出：是否区分已知/未知、是否给出来源与下一步、是否编造。
5. **建立第一个来源与人物**：
   - 翻到 `Source_Register.md`，把旧证件/族谱/口述登记为 `SRC0001`（无 URL 写 `null`）。
   - 在 `people/` 建一位已故祖先 `P000001`（`status: lead`、`evidence_tier: speculative`，只有确有依据才升级）。
   - 在 `families/` 建对应家庭，确保与人物 `family_ids` 互反；不确定的关系写 `unknown`。
6. **完成第一周清单**：[checklists/first-week.md](../checklists/first-week.md)（包括给 1–2 位长辈打电话、准备访谈、拍/扫至少一份原件）。
7. **运行校验**：
   ```bash
   scripts/validate-vault /path/to/my-vault
   scripts/privacy-audit-repo   # 仅仓库用；本地库按分享前清单人工检查
   ```
8. **选定下一条路径**：祖籍地调查（[工作流](ancestral-origin-investigation.md)）、族谱（[工作流](jiapu-scan-analysis.md)）或海外反向寻根（[工作流](overseas-chinese-reverse-tracing.md)）。

## 人工复核检查点

- [ ] 我只写了知道的，未知处留空/`null` 或 `lead`，没有为了填满模板而猜？
- [ ] 在世者/敏感资料已设 `private`/`family`，没有放进公开聊天或外部 AI？
- [ ] 提示词输出没有直接写入主库；先对照复核卡并核对原始来源？
- [ ] `_meta/huaren-vault.yml` 的 `fictional: false`（真实库）？

## 输出

- 可用的私人研究库（含元数据、首页、问题、来源 1 条以上、至少 1 人物与 1 家庭）。
- 3 个研究问题、隐私边界与首周任务。
- 下一次访谈/查档的最小计划。

## 禁止事项

- 不把真实资料复制进仓库的 `fixtures/`、`examples/` 或 `vault-template/`。
- 不让 AI 编造“家族起源故事”或补全祖先。
- 不在第一天就追求完整树；先建立可核对的少量记录。
- 不把在世者信息发到公开论坛或外部 AI 做“测试”。
