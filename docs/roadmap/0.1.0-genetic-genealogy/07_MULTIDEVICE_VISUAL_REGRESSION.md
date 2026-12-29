# 多设备视觉回归报告（0.0.7）

> 已执行本机无头 Chrome（CDP `Emulation.setDeviceMetricsOverride`）截图并人工核对；真机与 Playwright 仍标注「待验证」。

## 已生成并人工核对的截图

位置：`docs/brand/screenshots/007-*.png`（本地合并站点 `docs/` + `apps/family-atlas/dist`，`http.server` + CDP）。

| 文件 | 视口 | 内容 | 核对结论 |
|---|---|---|---|
| `007-landing-desktop-1440.png` | 1440×900 | 主站落地页（0.0.7 定位、7 项统计含 DNA 评测、DNA 能力卡） | 正常 |
| `007-landing-mobile-390.png` | 390×844 | 落地页移动视口 | 正常 |
| `007-workbench-onboarding-1440.png` | 1440×900 | 工作台首次引导（9 项导航、全局搜索、5 种引导卡，无虚构统计） | 正常（曾发现 `parseGedcom('')` 抛错与 flex 挤压，已修复并复验） |
| `007-workbench-onboarding-390.png` | 390×844 | 工作台首次引导移动视口 + 5 项底部导航 | 正常（曾发现顶栏挤压，已修复并复验） |
| `007-overview-data-1440.png` | 1440×900 | 载入纯虚构演示后的研究总览（5 人物 / 5 DNA 匹配 / 2 聚类 / 1 三角验证 / 3 冲突） | 正常 |
| `007-dna-overview-1440.png` | 1440×900 | DNA 工作区（9 个二级页标签、档案 ID、导入条） | 正常 |
| `007-evidence-1440.png` | 1440×900 | 证据核验中心（26 节点 / 44 边 / 3 冲突、轨道筛选） | 正常 |

## 响应式断点（代码层）

| 断点 | 布局 | 实现 |
|---|---|---|
| PC ≥951px | 左导航 + 中工作区 + 右详情（家族图谱 / DNA 双栏） | `styles.css`、`modules.css` |
| 平板 761–950px | 两栏（导航收窄为图标栏，主区单栏） | `@media (max-width: 950px)` |
| 手机 ≤760px | 5 项底部导航 + 抽屉；关键控件 ≥44px 触控高度 | `@media (max-width: 760px)`、`BOTTOM_NAV` |
| 正文关键控件 | 字号 ≥11px | 全部 76 处 10px 已提升到 11px |

## 待验证

- 真机（iPhone / iPad / Android / PC）：**待真机验证**。
- Playwright 自动化跨视口回归：**待验证**。
- 平板 768×1024 与桌面 DNA 子页逐一截图：本次未逐一生成，标注待验证。
