# uRoot 0.0.4 响应式测试报告 / Responsive Test Report

> 区分「自动化/静态通过」与「待真机验证」。本版本未做真实设备截图，所有真机项如实标注待验。

## 断点与规则（静态通过）
| 设备 | 宽度 | 规则 |
|---|---|---|
| 手机 | 320 / 360 / 375 / 390 / 430px | 汉堡菜单、Hero 单栏、卡片单栏、指标 3 列（≤360px 两列）、触控 ≥44px、Safe Area |
| 平板 | 768 / 820 / 1024px | Hero 收紧双栏、流程与 GPS 图例三列、快速开始两列 |
| 桌面 | 1280 / 1440 / 1920px | 容器 1200px、Hero 双栏、卡片三列、指标六列 |

- 修复了 0.0.3 前 761–920px 导航消失/横向滚动的问题：≤640px 明确汉堡菜单，641–1024px 保留内联导航。
- 320px 保护与 `overflow-x` 控制已在 CSS 中处理。

## 自动化通过
- Atlas typecheck + 27 tests + Vite build 全绿。
- Pages smoke test 校验品牌资产、tokens、sitemap、robots 与版本 0.0.4。
- Python 6 校验与 94+ 项测试通过。

## 待真机验证（未执行，不虚报）
- iPhone Safari：主屏幕安装后启动、横竖屏、手势缩放。
- iPad Safari：横竖屏切换、两栏布局。
- Android Chrome：安装、离线、ZIP 文件选择。
- Android 平板：大型家族树与手势。
- PC Chrome / Edge / Safari：文件导入、数据恢复。
- Playwright 多视口截图回归基线尚未建立。

> 建议在后续版本用 Playwright 建立 320/390/820/1440px 视口回归截图，并补充真机验收记录后再将以上项目标记为通过。
