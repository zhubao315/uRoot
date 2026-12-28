# 下一代架构建议 / Architecture Recommendation

> 核心判断：保留 Python 研究引擎与 Markdown/YAML 正式数据体系，以 React Family Atlas 为统一客户端，先完成响应式 PWA，再逐步通过 Capacitor 扩展原生能力。不推倒重做，不全面 Rust / Flutter / React Native 化。

## 1. 一码多端（One Codebase）

```text
React 19 + TypeScript + Vite            统一 UI、业务组件、家族数据模型、导入导出、证据展示
   ├── Web PWA        桌面浏览器 / 移动主屏幕安装 / 离线
   ├── Capacitor（后续） iOS / Android 原生能力（不复制业务逻辑）
   └── Desktop        大屏研究工作区

统一本地数据与加密服务层
   IndexedDB / 原生安全存储 / 加密备份 / 文件访问 / 数据迁移

唯一正式研究数据标准
   Markdown / YAML · GEDCOM · uRoot 数据规范 · Python 研究引擎（保留）
```

## 2. 职责边界（不可因多端改造而削弱）

| 层 | 职责 | 不得越界 |
|---|---|---|
| Python | 研究流程、数据验证、档案处理、GEDCOM、AI 研究编排 | 不写浏览器 UI |
| React | 交互、资料浏览、研究工作区、可视化、移动体验 | 不自动合并人物、不升级证据、不直接写正式 Vault |
| Markdown/YAML | 正式研究数据的唯一主格式 | 不被 IndexedDB 替代 |
| SQLite / IndexedDB | 客户端索引、工作缓存、可选加密副本 | 不作为正式数据源、不上传 |
| Capacitor | 后续增加原生能力 | 不复制一套业务逻辑 |

## 3. 技术决策与理由

| 决策 | 选择 | 理由 |
|---|---|---|
| 客户端框架 | 继续 React + TS + Vite | 已有可用实现，无性能剖析证明需重写 |
| 安装形态 | PWA 优先 | 一套代码覆盖多数跨设备需求，安装与离线由浏览器/OS 提供 |
| 原生容器 | Capacitor（后置） | 复用 Web UI 与业务逻辑，官方支持 iOS 16+ |
| 跨端文件交换 | ZIP 为统一格式 | 兼容 iOS/Android 文件选择器，保留原始目录结构 |
| 本地存储 | IndexedDB + Web Crypto AES-GCM | 浏览器原生、零依赖、符合不自行发明密码学原则 |
| 云同步 | 客户端 E2EE（后置接口） | 服务端只存密文，冲突人工解决，不自动合并 |
| 目录选择 | `showDirectoryPicker()` 渐进增强 + ZIP 兜底 | Safari/iOS 不支持目录选择器 |

## 4. 视觉与设计系统（0.0.2 起）

- Deep Navy `#14243B`、Cool White `#F7F9FC`、Archive Blue `#3474B8`、Heritage Green `#39816F`（绿色表示已核验）。
- 定位「现代数字档案馆」，支持 Light / Dark / 系统模式；减少大面积米白、复古纸张与金色装饰。
- 触控目标 ≥44×44 CSS px，移动端不大量使用 8px/9px 字号，遵循 WCAG 2.2 AA。

## 5. 明确不做的路线

- 不重写 Python 研究引擎（最有价值的知识与研究底座）。
- 不把 Family Atlas 永远局限于只读展示器，但也不让它替代正式 Vault。
- 不把跨设备同步等同于「把资料放进云端」，隐私与可信度优先于便利性。
