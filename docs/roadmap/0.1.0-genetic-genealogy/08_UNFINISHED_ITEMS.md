# 未完成事项（0.0.7）

> 如实列出 Planned / Not Implemented / 待验证项，不写作已完成。

## 编码未完成（Planned / Not Implemented）

1. **真实 AI Provider 网关**：Tool Calling、结构化输出、多模态档案解析、费用统计、任务恢复与执行轨迹；当前仅 `local_deterministic_simulation`。
2. **外部在线查档与盲评**：真实档案平台连接、外部盲评成绩；当前不伪造，只出材料包。
3. **可选 VCF/SNP 本地解析**：第一阶段明确拒绝原始基因型文件，后续版本可在合规与本地加密前提下评估。
4. **DNA 架构图 SVG**：0.0.7 更新了落地页核心能力卡片与六层引擎架构图文案，尚未新增独立的「四轨道 DNA 融合架构图」SVG。
5. **大规模性能与 Web Worker 迁移**：前端同步计算未迁至 Worker，未做 10,000 人物 / 100,000 匹配基准。
6. **PC 三栏布局中的右详情联动**：DNA 与证据中心当前为双栏，未与家族图谱右详情面板做跨页统一三栏。

## 验证未完成（待验证）

7. 真机（iPhone / iPad / Android / PC）多视口视觉回归。
8. Playwright 自动化跨视口回归。
9. 第三方检测平台真实导出文件的字段兼容（AncestryDNA / 23andMe / MyHeritage / FamilyTreeDNA）。
10. 独立渗透测试与安全审计。
11. 线上 Pages smoke test 与 Release `Kit version: 0.0.7`（发布后验证）。
12. 真实用户大规模 Vault + DNA 组合升级演练。

## 合规与法律

13. 中国人类遗传资源管理条例实施细则、PIPL、GDPR、GINA 的具体法律评估须由使用者或专业法律顾问完成；本工具不构成法律或医学意见。
