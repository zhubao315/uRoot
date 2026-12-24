# 不用 Obsidian：纯文本与编辑器设置（No-Obsidian Setup）

> 适用：不想安装 Obsidian，或需要在手机/旧电脑/离线环境编辑研究库。所有工具与校验都不依赖 Obsidian。  
> 相关：[初学者 02：Obsidian 设置](beginner-02-obsidian-setup.md)、[vault-template/README.md](../vault-template/README.md)、[数据模型](../reference/vault-data-model.md)

## 1. 核心事实

研究库就是一个普通文件夹：Markdown 文件（YAML frontmatter + 正文）、附件、一个 `_meta/huaren-vault.yml`。Obsidian 只是可视化编辑器；没有它，你用任何文本编辑器都能完成全部工作，`scripts/validate-vault` 也不依赖 Obsidian。

## 2. 推荐工具（任选其一，均非必需）

| 场景 | 工具建议 | 说明 |
|---|---|---|
| Windows | Notepad++ / VS Code / Obsidian（可选） | 保存为 UTF-8（无 BOM 更稳）；关闭自动“智能引号”替换 YAML 引号 |
| macOS | VS Code / CotEditor / BBEdit | 注意系统“智能引号”会把 `"` 替换成弯引号，YAML 会坏 |
| Linux | VS Code / Kate / Neovim / Micro | 任意 UTF-8 编辑器 |
| 手机/平板 | 支持纯文本的编辑器 + 本地文件夹 | 避免网盘自动把 `.md` 同步到公开链接；谨慎编辑 YAML 缩进 |
| 只读/快速查看 | 任意 Markdown 预览器/终端 `less` | YAML frontmatter 会显示为文本，这是正常的 |

> 不需要数据库、不需要账号、不需要联网。可选 `lunardate`/`tesseract` 仅在 OCR 与农历精确日换算时需要。

## 3. 建库步骤

1. 复制 `vault-template/` 到私人目录（如 `my-family-vault/`）。
2. 打开 `_meta/huaren-vault.yml` 修改 `title`、`vault_id`；真实库保持 `fictional: false`、`synthetic_marker: ""`。
3. 需要用模板时，复制 `_templates/<type>.md` 里的内容到对应文件夹的新文件：
   - 文件名：`<ID>-<短描述>.md`（如 `P000001-chen-yongfu.md`、`SRC0001-chen-jiapu.md`）；
   - 必填键不可省（`id`、`entity_type`、`title`、`status`、`evidence_tier`、`source_ids`、`privacy`、`created`、`updated` 等）；
   - 修改正文说明，保留可读的来源与推理。
4. 附件放 `attachments/originals/`（不改写原件），`document` 里写相对路径。
5. 每完成一批修改，运行：
   ```bash
   /path/to/huaren-roots/scripts/validate-vault /path/to/my-family-vault
   ```
6. 可用任意方式备份（带版本的本地备份、加密压缩包、你信任的同步服务），但避免把真实库放进公开仓库或共享链接。

## 4. YAML 手工编辑要点

- 用空格缩进（不要 Tab）；冒号后留一个空格：`level: private`。
- 字符串含 `:`、`#`、引号或以 `[`/`{` 开头时加引号：`title: "陈氏：族谱笔记"`。
- 列表：
  ```yaml
  source_ids:
    - SRC0001
    - SRC0002
  ```
  或行内：`source_ids: [SRC0001, SRC0002]`。
- 多行文本用 `|`：
  ```yaml
  raw_text: |
    守仁公：長子永福，次子永祿。
  ```
- 日期对象字段较多时逐行缩进；不确定的 `gregorian` 可整个省略。
- 布尔值写 `true`/`false`，不要写 `是/否`；`null` 写 `null` 或留空并确认校验器接受的位置。
- 常见解析错：Tab 缩进、冒号后缺空格、中文/弯引号当 YAML 引号、列表项前少了 `-`、重复键。

## 5. 没有 Obsidian 的“链接”和视图

- 正文可用标准 Markdown 相对链接：`[族谱来源 SRC0001](../sources/SRC0001-chen-jiapu.md)`；在任何 Markdown 预览器/VS Code 都可点击。
- `Home.md`、`Timeline.md`、`Source_Register.md` 是普通 Markdown 表格/列表，手动维护即可。
- 需要图谱时，可写简单脚本来读 YAML frontmatter（本仓库提供 Python `scripts/huaren` 模块可借鉴），但**不要**让脚本自动修改库；本工具箱不含自动绘图器。
- 搜索用编辑器全文搜索（搜 `SRC0001`、`陈金木`、`Tan Kim Bok`、`jisi` 等）。

## 6. 可选：命令行小工具

```bash
# 校验单个库（JSON 报告）
/path/to/huaren-roots/scripts/validate-vault /path/to/my-family-vault --json

# 日期换算（不写库）
/path/to/huaren-roots/scripts/calendar_convert --raw "光緒二十三年"

# 姓名候选（永不自动合并）
/path/to/huaren-roots/scripts/name_match --a "Tan Kim Bok" --b "陈金木"

# 历史地名线索
/path/to/huaren-roots/scripts/place_resolve "福建同安樟溪"

# 导出 GEDCOM（默认排除在世/未知）
/path/to/huaren-roots/scripts/gedcom_export /path/to/my-family-vault --version 7.0.18 -o /tmp/family.ged
```

（把 `/path/to/huaren-roots` 替换为你实际放置工具箱的路径；公开文档不写固定个人主目录路径。）

## 7. 隐私与备份检查

- 不在公开网盘/公开 Git 仓库存真实库；共享前按 [分享前清单](../checklists/share-safely.md)。
- 删除/更换设备前确认备份可读；不要把唯一原件只放手机。
- 敏感口述录音/证件扫描用加密存储；公开分享只给去标识化副本或 GEDCOM 公开导出。
- 如果用外部 AI 助手，先按 [什么是 AI 能做的与不能做的](../reference/what-ai-can-and-cannot-do.md) 脱敏。

## 8. 常见问题

| 问题 | 处理 |
|---|---|
| 编辑后校验报 YAML 解析错 | 检查 Tab、冒号空格、引号；用 `python3 -c` 或校验器定位行 |
| 文件名改了导致引用失效 | 引用以 ID 为准；文件名保持 `<ID>-...`，不要改 ID |
| 手机编辑器自动改引号 | 关闭智能标点；只改正文，不在手机上大改 YAML |
| 想预览图谱 | 无 Obsidian 时可暂时用 Obsidian 只读打开；不影响母版 |
