# uRoot 0.0.4 视觉回归报告 / Visual Regression Report

> 本版本完成品牌资产与页面重写，自动化构建与资源完整性检查通过；基于真实浏览器的截图基线尚未建立，明确标注待补。

## 已完成的静态与构建校验
| 项 | 状态 |
|---|---|
| 三张 SVG 插画（hero / architecture / gps-ladder）使用统一 token 色值 | 通过 |
| Logo 五版本 + favicon + app-icon + OG 图存在且同步 | 通过 |
| 主站 `index.html` 引用 `tokens.css`、品牌 favicon、OG/Twitter 元信息 | 通过 |
| Pages smoke test 校验品牌资产、tokens、sitemap、robots、版本 0.0.4 | 通过 |
| Atlas 构建产物包含统一 Symbol 与 `tokens.css` 变量 | 通过 |

## 截图基线（待补 / 待真机验证）
- 桌面 1440px 首页、手机 390px 首页、平板 820px 首页。
- Atlas 家族树、人物档案、移动端底部导航。
- GPS 证据图与架构图在 320px 下的可读性。

> 说明：0.0.4 未引入 Playwright 截图回归测试；建议在后续版本建立多视口截图基线，避免仅用单桌面窗口缩放验收。当前所有「待补」项不作为已通过结论。
