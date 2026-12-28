# uRoot 0.0.4 可访问性报告 / Accessibility Report

> 目标：WCAG 2.2 AA。以下为源码层面的自查结果，真实屏幕阅读器与键盘实测待补。

## 已实现
- 跳转正文链接（`.skip` / `.skip-link`）。
- 语义结构：`header / nav / main / section / footer`、合理 H1/H2/H3、`aria-label`、`aria-expanded`、`aria-controls`、`aria-current`。
- 汉堡菜单按钮有 `aria-expanded` 与动态 `aria-label`，键盘可操作。
- `:focus-visible` 焦点样式；主站触控目标 ≥44px（`.btn`、`nav a`、`.nav-toggle`、`.doc-links a`）。
- 正文移动端 ≥14px，Atlas 最小字号由 7–9px 提升至 10–11px。
- GPS 证据状态不只靠颜色区分，同时提供图标（✓ / i / ? / — / ×）与文字标签。
- `prefers-reduced-motion` 关闭动画；`color-scheme` 与 `viewport-fit=cover`、Safe Area 留白。

## 待实测
- 真实屏幕阅读器（VoiceOver / TalkBack / NVDA）朗读顺序。
- 全键盘 Tab 遍历与焦点陷阱检查。
- 对比度在深色模式与 320px 下的逐项核算。

## 结论
源码层面满足 WCAG 2.2 AA 的主要结构要求；真实辅助技术实测标注「待真机验证」，不虚报为已通过。
