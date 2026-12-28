# 技术债登记 / Tech Debt Register

> 每项标注：当前实际状态、证据位置、风险、用户影响、解决建议、依赖关系、验收条件。

| ID | 位置 | 当前实际状态 | 风险 | 用户影响 | 解决建议 | 依赖 | 验收 |
|---|---|---|---|---|---|---|---|
| TD-01 | `apps/family-atlas/src/styles.css` | 0.0.1 存在 `html/body{min-width:360px}` | 高 | 320px 窄屏横向溢出 | 移除固定最小宽度，改流式布局 | 无 | 320px 无横向滚动 ✅ 0.0.2 |
| TD-02 | `apps/family-atlas/src/local-store.ts` | 0.0.1 单 `current` 工作区、未加密 | 极高 | 同设备泄露、无法多项目 | 多工作区 + AES-GCM 加密 | Web Crypto | 加密/恢复测试 ✅ 0.0.2 |
| TD-03 | `apps/family-atlas/src/vault-import.ts` | 依赖 `showDirectoryPicker()` | 高 | iOS/Safari 无法选目录 | ZIP 通用通道 + 多选兜底 | ZIP 模块 | ZIP 往返测试 ✅ 0.0.2 |
| TD-04 | `public/manifest.webmanifest` | 0.0.1 仅 SVG 图标 | 高 | Chromium 无法安装 PWA | 补 192/512 PNG、maskable、Apple Touch Icon | Pillow 生成 | 安装清单完整 ✅ 0.0.2 |
| TD-05 | `public/sw.js` | 0.0.1 仅静态缓存、无更新提示 | 中 | 版本更新滞后 | SW 版本管理 + 更新通知 | 无 | 更新提示测试 ✅ 0.0.2 |
| TD-06 | `.github/workflows/family-atlas.yml` | 0.0.1 仅构建测试，不发布 | 极高 | Atlas 未上线 | 统一 Pages Actions 发布到 `/atlas/` | Pages Source 切换 | smoke test ✅ 0.0.2 |
| TD-07 | `docs/index.html` | 0.0.1 无 Atlas 入口、移动端导航隐藏 | 高 | 用户找不到工作台 | 增加工作台入口 + 底部导航 | 无 | 入口可点达 ✅ 0.0.2 |
| TD-08 | `src/main.tsx` | 视图与状态集中单文件 | 中 | 维护成本高 | 拆分模块（渐进，不重写） | 无 | 类型检查通过 ◐ 部分改善 |
| TD-09 | `FamilyTree` | 0.0.1 单人物邻接视图 | 高 | 大家族浏览繁琐 | 多代视图 + 缩放聚焦 | 无 | 多代渲染测试 ⬜ 0.0.2 增强 |
| TD-10 | `MapView` | 0.0.1 名为「迁徙地图」但无坐标 | 中 | 用户误以为有地图 | 更名「迁徙记录」+ 地理证据模型 | 无 | 命名与证据展示 ✅ 0.0.2 |
| TD-11 | `story` 视图 | 0.0.1 `ready:false` | 中 | 规划功能不可用 | Family Story（史实/传说分区） | 已审核数据 | 分区展示 ✅ 0.0.2 |
| TD-12 | Python ↔ TS 契约 | 0.0.1 无共享 golden fixtures | 高 | 双端解析漂移 | 共享契约校验脚本与 fixtures | 无 | 跨语言校验 ✅ 0.0.2 |
| TD-13 | Capacitor 原生 | 0.0.1 无原生工程 | 中高 | 无原生安装包 | P6 阶段封装 | PWA 成熟 | ⬜ 后置 |
| TD-14 | 云同步 | 0.0.1 无 | 中高 | 无法跨设备同步 | P7 E2EE 接口与实现 | P3 加密 | ⬜ 后置 |

## 清债原则

- 不通过删除测试或降低约束来「清偿」技术债。
- 真机相关问题（TD-03/04 在 iOS、TD-06 在 Pages）在未真机验证前不得标记完成。
