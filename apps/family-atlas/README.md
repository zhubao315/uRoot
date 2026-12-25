# Family Atlas · uRoot

Family Atlas 是 uRoot 的本地可视化研究模块，不改变 uRoot 正式品牌，也不替代 Markdown/YAML Vault 母版。

## 当前可运行范围

- 本地导入 UTF-8 GEDCOM 文件（最大 20 MB），或只读导入 Obsidian/uRoot Vault：支持选择 Vault 文件夹；不支持目录选择的浏览器可分批选择带稳定 ID 的实体 Markdown 文件。
- Vault 导入仅读取 `people/`、`families/`、`sources/`、`places/`、`migrations/`、`events/` 与 `_meta/uRoot-vault.yml` 的 YAML frontmatter，不读附件或 Markdown 正文，不改写源文件；最多 10,000 个文件、合计 24 MB 可读 frontmatter。GEDCOM 与 Vault 数据均不上传、不自动保存。
- 浏览家族树、人物档案、来源列表与按原文日期排列的时间线。
- 显示互反关系缺失、未解析来源、未知生存状态与其他导入提示；不据姓名合并人物、不补造缺失事实。
- 迁徙页展示 Vault 明确记录的路线端点与来源，但不绘制坐标节点、不做地理编码或路线推断；Family Story 暂未启用。
- 首次联网打开后可缓存应用静态资源供离线打开。默认不保存导入的数据；刷新或关闭页面即清除。用户可主动确认将资料保存到此来源的 IndexedDB，供之后离线恢复：GEDCOM 保存原文与解析视图，Vault 只保存解析视图；Service Worker 不缓存导入的家庭数据。
- 可以随时删除浏览器中的保存副本；删除后当前标签页中的数据仍保留到刷新或关闭。

**隐私边界：** IndexedDB 保存副本未加密；能访问此浏览器配置文件或运行在同一网站来源下的脚本都可能读取它。请勿在共享或不受信任的设备上保存真实家庭资料。本版本不提供公开分享、加密存储或 GEDCOM 往返写回。

## 本地运行

```bash
cd apps/family-atlas
npm ci
npm run dev
```

## 验收命令

```bash
npm test
npm run typecheck
npm run build
```

当前虚构示例位于 `src/demo.ged`，其中人物、关系、来源与地点全部是合成数据，不对应真实家庭或档案。
