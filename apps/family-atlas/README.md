# uRoot 研究工作台（技术目录 `apps/family-atlas`）

uRoot 研究工作台是 uRoot 全球寻根研究平台的本地优先多端研究界面（PWA），不替代 Markdown/YAML Vault 母版。正式发布地址（兼容路径）：<https://zhubao315.github.io/uRoot/atlas/>。技术目录名 `apps/family-atlas` 保留，用户可见界面统一称「uRoot 研究工作台」。

## 0.0.2 新增能力

- **PWA**：192/512 PNG、maskable、Apple Touch Icon、`viewport-fit=cover`、完整 Manifest、安装提示与 iOS/Android 安装引导；Service Worker 版本管理与更新通知，只缓存静态 App Shell、不缓存家庭数据。
- **响应式与设计系统**：Deep Navy / Cool White / Archive Blue / Heritage Green，Light / Dark / 系统模式；移除 `min-width:360px`，320px 起无横向溢出，移动端底部导航、44px 触控目标。
- **跨端文件交换**：ZIP 导入导出（保留原始目录结构与文件内容，可恢复完整 Vault），ZIP Slip / 路径穿越 / 解压炸弹 / 重复 ID / 数量与大小限制防护与导入预览。
- **数据安全**：多研究项目工作区（独立 ID、数据版本、加密与备份状态）；Web Crypto AES-GCM + PBKDF2 本地加密（随机 salt/IV，密钥不明文存储）；带版本 `.uroot` 加密备份与完整性校验；兼容 `schemaVersion:1` 无损迁移。
- **产品能力**：家族树邻接与人物定位，迁徙记录（按地理证据模型呈现，不绘无依据坐标），家族故事草稿（严格区分「史实（附来源）」与「待考 / 家族传说」；AI 不直接写入正式 Vault）。

## 当前可运行范围

- 本地导入 UTF-8 GEDCOM 文件（最大 20 MB），或只读导入 Obsidian/uRoot Vault：支持选择 Vault 文件夹；不支持目录选择的浏览器可分批选择带稳定 ID 的实体 Markdown 文件。
- Vault 导入仅读取 `people/`、`families/`、`sources/`、`places/`、`migrations/`、`events/` 与 `_meta/uRoot-vault.yml` 的 YAML frontmatter，不读附件或 Markdown 正文，不改写源文件；最多 10,000 个文件、合计 24 MB 可读 frontmatter。GEDCOM 与 Vault 数据均不上传、不自动保存。
- 浏览家族树、人物档案、来源列表与按原文日期排列的时间线。
- 显示互反关系缺失、未解析来源、未知生存状态与其他导入提示；不据姓名合并人物、不补造缺失事实。
- 迁徙页展示 Vault 明确记录的路线端点与来源，但不绘制坐标节点、不做地理编码或路线推断；家族故事草稿（Family Story）已启用，严格区分「史实（附来源）」与「待考 / 家族传说」，AI 不直接写入正式 Vault。
- 首次联网打开后可缓存应用静态资源供离线打开。默认不保存导入的数据；刷新或关闭页面即清除。用户可主动确认将资料保存到此来源的 IndexedDB，供之后离线恢复：GEDCOM 保存原文与解析视图，Vault 只保存解析视图；Service Worker 不缓存导入的家庭数据。
- 可以随时删除浏览器中的保存副本；删除后当前标签页中的数据仍保留到刷新或关闭。

**隐私边界：** 未设置口令的 IndexedDB 副本未加密；可设置口令启用 AES-GCM 本地加密，或导出 `.uroot` 加密备份跨设备恢复。密钥仅存于内存，口令遗忘无法恢复。本版本不提供公开分享、云同步或 GEDCOM 往返写回；真机安装与离线验收见 `docs/roadmap/ACCEPTANCE_CRITERIA.md`（标注待真机验证）。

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
