# 安全与隐私审计 / Security & Privacy Audit

> 原则：家族资料可能含真实姓名、出生日期、家庭关系、地址、在世者信息与家族历史。**隐私与可信度优先于便利性**；不把未加密数据直接上云，不自行发明密码学算法。

## 1. 威胁模型

| 资产 | 威胁 | 缓解 |
|---|---|---|
| 正式研究库（Markdown/YAML） | 误上传、AI 未经审批改写 | 本地优先，Python 引擎 Proposed Patch 人工审批链 |
| 客户端 IndexedDB 副本 | 同设备其他用户/脚本读取 | 0.0.2 可选 AES-GCM 加密；未加密副本明确告知 |
| 加密备份 `.uroot` | 口令破解、文件篡改、重放 | PBKDF2 高迭代 + 随机 salt + 随机 IV + 完整性校验 |
| Service Worker Cache | 缓存家庭资料导致外泄 | 仅缓存静态 App Shell，不缓存用户数据 |
| ZIP 导入 | ZIP Slip / 路径穿越 / 解压炸弹 / 重复 ID | 路径规范化、数量/大小上限、解压比校验 |

## 2. 加密设计（0.0.2）

- **算法**：Web Crypto API `AES-GCM`（256 bit）+ `PBKDF2`（SHA-256，>= 310000 迭代）；均为浏览器原生标准，零第三方密码学实现。
- **密钥派生**：每个备份独立随机 salt（16 字节），由用户口令派生；密钥仅存于内存，不明文写入 IndexedDB / localStorage。
- **IV**：每次加密使用独立随机 12 字节 IV。
- **完整性**：AES-GCM 认证标签 + 明文头哈希校验；口令错误或文件损坏时明确报错并拒绝覆盖。
- **锁定**：支持显式锁定与超时锁定，清除内存中的派生密钥。

## 3. `.uroot` 备份格式（带版本）

```json
{
  "format": "uroot-encrypted-workspace",
  "format_version": 1,
  "schema_version": "1.0",
  "kdf": { "algorithm": "PBKDF2", "hash": "SHA-256", "iterations": 310000, "salt_b64": "..." },
  "cipher": { "algorithm": "AES-GCM", "iv_b64": "..." },
  "checksum": "sha256-of-plaintext-header",
  "ciphertext_b64": "..."
}
```

- 恢复时校验格式版本、Schema 版本、KDF 参数、完整性摘要与解密口令；任一项失败不写入工作区、不删除旧数据。

## 4. 数据迁移

- 兼容 `schemaVersion:1`（单 `current` 未加密副本）无损升级至多工作区；升级过程不删除旧数据库，失败可回滚。

## 5. 仓库级隐私审计实测

- `scripts/privacy-audit-repo`：PII 规则（身份证、手机号、邮箱、token、用户路径）+ fixtures 虚构标记检查；0.0.2 全量通过（0 命中）。
- 私有个案关键词（真实姓名/地点/档案号）在公开仓库与 Pages 均为 0 命中。
- `examples/` 与 `fixtures/` 全为纯虚构并带合成标记。

## 6. 诚实局限

- 加密依赖浏览器 `crypto.subtle`，仅在现代安全上下文（HTTPS / localhost）可用；不安全上下文会明确禁用加密功能而非降级为明文。
- 口令由用户自行保管，遗忘无法恢复；本系统不提供密钥托管或找回。
- 端到端加密云同步（P7）与原生安全存储/生物识别（P6）尚未实现，仅保留接口规格。
