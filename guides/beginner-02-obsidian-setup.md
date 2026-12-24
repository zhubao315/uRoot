# 初学者 02：Obsidian 快速设置（Obsidian Setup）

> 适用：想用 Obsidian 阅读/编辑研究库（10–15 分钟）。不用 Obsidian 也可以，见 [无 Obsidian 设置](no-obsidian-setup.md)。  
> 相关：[vault-template/README.md](../vault-template/README.md)、[初学者 01](beginner-01-what-is-root-tracing.md)、[工作流：开始使用](../workflows/getting-started.md)

## 为什么用 Obsidian（以及不为什么）

**适合**：本地 Markdown 文件夹、双向链接、图谱、模板、属性（frontmatter）显示、离线、无账号也可用。  
**不适合**：把库同步到公开服务、在 Obsidian 里装不可信插件处理敏感资料、把它当“自动生成家谱”工具。  
**重要**：Markdown + YAML 是母版；Obsidian 只是编辑器/查看器。卸载 Obsidian 不影响库。

## 1. 复制模板

1. 找到本仓库的 `vault-template/` 文件夹。
2. 复制整份到你的私人位置（如文档目录下的 `my-family-vault/`），**不要**直接改仓库里的模板。
3. 打开 `my-family-vault/_meta/huaren-vault.yml`，改 `title`、`vault_id`（保留 `schema_version: "1.0"`、`fictional: false`、`synthetic_marker: ""`）。

## 2. 在 Obsidian 打开库

1. 安装 Obsidian 桌面版（Windows/macOS/Linux；从官网下载）。
2. 启动 → “Open folder as vault / 打开文件夹作为仓库” → 选 `my-family-vault/`。
3. 若提示“是否信任作者/启用插件”：模板不含社区插件，不需要开启；只开核心插件。
4. 打开 `Home.md` 作为首页；可在设置里把它设为启动页（或每次手动打开）。

## 3. 推荐核心设置（Settings）

- **Files & Links → New link format**：`Relative path to file` 或 `Shortest path`（避免绝对路径）。
- **Attachments → Default location for new attachments**：确认相对路径；建议手动放 `attachments/originals/`（原件）与 `attachments/derived/`（派生图），不要覆盖原件。
- **Editor → Properties in document**：显示 YAML frontmatter（可见即可；不要依赖它校验）。
- **Templates**（核心插件）：模板目录指向 `_templates/`；本模板不依赖自动变量填 ID，ID 仍由你手动按规范分配（如 `P000001`、`FAM000001`、`SRC0001`）。
- **Backlinks / Outgoing links / Outline**：建议开启，便于看来源与人物关系。

## 4. 目录怎么用

| 位置 | 用途 |
|---|---|
| `Home.md` | 导航首页（研究问题、活跃人物、最近更新） |
| `_meta/huaren-vault.yml` | 库级元数据（不要删） |
| `people/` `families/` `clans/` … | 每实体一个 Markdown 文件（文件名以 ID 开头） |
| `_templates/` | 14 类实体模板（复制到对应文件夹再改，不直接改模板文件） |
| `attachments/originals/` | 原件扫描/照片（不改写） |
| `Research_Log.md` `Open_Questions.md` `Research_Strategy.md` `Source_Register.md` `Timeline.md` `Privacy_and_Sharing.md` | 工作笔记与登记表 |

第一次新建实体：在 Obsidian 新建文件（如 `people/P000001-chen-yongfu.md`），粘贴对应模板，替换 ID、标题与字段，保留必填键。**不要重编号已存在的 ID**。

## 5. 属性（YAML）怎么填才不报错

- 保持缩进与 `-` 列表格式；YAML 键的冒号后要有空格；值里含中文标点一般可解析，但若报错用普通引号或 `|` 块。
- 日期字段（`created`/`updated`/`accessed_date`/`submitted_date`）用 `YYYY-MM-DD`；库内“历史日期”用 date 对象（`raw`/`calendar`/`precision`，可选 `gregorian`）。
- `privacy`、`name`/`date` 等嵌套对象至少保留模板里的键；不确定的可写 `null`（按校验器允许）。
- 每次编辑后可在终端跑校验（Obsidian 内不会自动校验）：
  ```bash
  /path/to/huaren-roots/scripts/validate-vault /path/to/my-family-vault
  ```

## 6. 附件与命名

- 原件：`attachments/originals/`（如 `SRC0001-jiapu-v03-p012-01.tif`）；派生增强/裁切：`attachments/derived/`，并在 `document.capture_note` 说明。
- 文件名避免真实在世者姓名、住址、证件号；用 ID/卷/页/化名。
- 图片元数据（GPS/设备）公开前清除；受限文献扫描件保持私有。
- 在 `document` 里登记 `file`/`pages` 相对路径；校验器会确认文件存在且无 `..` 或绝对路径。

## 7. 链接与关系

- 正文可用 Obsidian `[[P000001]]` 或标准 Markdown 相对链接；仓库的 `validate-repo` 只检查标准 Markdown 链接，库内双链由 Obsidian 处理。
- 机器可读的引用以 YAML 的 `*_id`/`*_ids` 为准（如 `source_ids`、`family_ids`、`place_id`）；正文链接只是注释。
- 需要图谱时，人物/家庭/来源之间靠 frontmatter 关联；Obsidian 图谱未必显示 YAML 引用（可另加正文链接）。

## 8. 备份、同步与隐私

- 本地备份（加密磁盘/版本化备份）；如用云同步，确认服务条款与加密，避免把私人/在世者资料公开。
- 不要把真实库放进本仓库或公开 GitHub；仓库只放虚构 fixtures。
- 分享前运行 `scripts/privacy-audit-repo`（仓库）并按 [分享前清单](../checklists/share-safely.md) 人工审查。

## 9. 常见问题

| 问题 | 原因/处理 |
|---|---|
| 属性显示成红字/解析错 | YAML 缩进/冒号/引号问题；用普通文本编辑器检查，跑 `validate-vault` |
| 模板插入后占位没替换 | 本模板不使用自动占位；手动填 ID/标题/必填字段 |
| 链接到别的笔记失败 | 相对路径/文件名变化；ID 文件名不要随意改 |
| 校验器说 `unknown source_id` | `source_ids` 里引用的 `SRC####` 文件不存在；先建来源 |
| 想改模板 | 改仓库需走贡献流程与测试；个人库可直接改自己的副本（保持必填键与枚举） |

读完继续：[初学者 03：怎样读族谱](beginner-03-read-a-jiapu.md)。
