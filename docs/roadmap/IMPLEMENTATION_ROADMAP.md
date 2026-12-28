# 实施路线图 / Implementation Roadmap

> 顺序推进，不一次性重构全仓库。第一轮交付 P0 → P1 → P2 → P3，第二轮 P4 → P5，后续 P6 → P7。

| 阶段 | 核心任务 | 优先级 | 0.0.2 状态 |
|---|---|---|---|
| P0 | Family Atlas 正式发布与统一主站入口 | 极高 | ✅ 已实施 |
| P1 | PWA 完整配置与移动端响应式、设计系统 | 极高 | ✅ 已实施 |
| P2 | ZIP 导入导出与跨端兼容 | 极高 | ✅ 已实施 |
| P3 | 本地加密、多工作区、加密备份与恢复 | 极高 | ✅ 已实施 |
| P4 | 家族树、迁徙记录、人物档案与家族故事 | 高 | ✅ 已实施 |
| P5 | Python 与 TypeScript 数据契约统一、质量验收 | 高 | ✅ 已实施 |
| P6 | Capacitor 原生 iOS / Android | 中高 | ⬜ 后置 |
| P7 | 端到端加密云同步 | 中高 | ⬜ 后置 |

## 第一阶段：应用正式上线（P0）
- 构建 `docs/` 主站与 `apps/family-atlas` 产物，合并为统一 Pages 站点，Atlas 部署到 `/atlas/`。
- 主站提供四个清晰入口：开始寻根、档案资源、研究引擎、研究工作台（Family Atlas）。
- GitHub Pages Source 切换为 GitHub Actions；部署后自动 smoke test。

## 第二阶段：全面多端适配（P1）
- 192/512 PNG、maskable、Apple Touch Icon、viewport-fit=cover、安装提示、SW 更新机制。
- 320px 起无横向溢出、移动端底部导航、44px 触控目标、Light/Dark、设计系统四色。

## 第三阶段：文件与数据安全（P2 + P3）
- ZIP 统一交换格式（保留原始路径与内容）+ 安全限制；多工作区 + AES-GCM 本地加密 + `.uroot` 加密备份 + schemaVersion:1 无损迁移。

## 第四阶段：研究工作台升级（P4）
- 多代家族树（不推断关系）、迁徙记录（地理证据模型）、人物档案增强、Family Story（史实/传说分区，AI 草稿须人工审核）。

## 第五阶段：原生应用（P6，后置）
- PWA 与数据安全成熟后，以 Capacitor 复用 Web 代码，接入 Files / SAF / 原生分享 / Keychain / Keystore / 生物识别。

## 第六阶段：端到端加密同步（P7，后置）
- 客户端加密后上传，服务端只存密文；版本历史、增量同步、冲突检测与人工语义冲突解决；禁止自动合并人物或更改已验证关系。
