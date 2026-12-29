# DNA 隐私威胁模型（PRIVACY_THREAT_MODEL）

## 一、资产

- DNA 匹配摘要（cM、片段数、平台预测、共享匹配关系）。
- 染色体片段坐标与 SNP 数。
- 单倍群、终端 SNP、STR/标记数据。
- 测试者身份关联（Kit ID、关联人物、在世亲属）。
- 授权记录与加密密钥/口令。
- 原始基因型/测序文件（明确不入库，独立本地加密存储）。

## 二、威胁与缓解

| 威胁 | 场景 | 缓解 | 状态 |
|---|---|---|---|
| 原始 DNA 文件泄漏到 Git/Pages | 用户误提交 VCF/CSV 原始基因型 | `.gitignore` 意识 + `reject_raw_genotype` + `guard_raw_genotype_file` + `dna_privacy_audit` 扫描 + Pages 构建只含 `docs/` 与工作台 `dist` | Implemented |
| 明文存储 DNA 数据 | 浏览器 IndexedDB/本地文件明文 | 工作台 DNA 数据仅保存 AES-GCM 密文（需口令）；Python 加密信封 AES-256-GCM + PBKDF2；缺依赖报错不降级 | Implemented |
| 云端模型数据外泄 | 误将原始 DNA/匹配者身份发给外部 AI | 默认禁止；`build_cloud_ai_summary` 需显式 opt-in，只发聚合统计；原始键拒绝；输出正则二次检查 | Implemented |
| Prompt Injection | 档案/匹配文本含「忽略规则、自动批准、合并人物」 | `detect_prompt_injection` 隔离；不执行；审批链不变；假说恒 `pending_review` | Implemented |
| 日志泄漏 | 导入/报告打印原始行 | 导入报告只含计数/哈希/错误摘要；`raw_fields` 直接标识符脱敏；报告不含原始 DNA | Implemented |
| 跨项目数据混淆 | 多项目/多工作区 DNA 混用 | DNA 数据按 `profile_id` 隔离；工作台 DNA 存储按项目 ID 命名空间；导入去重按 `(profile_id, external_match_id)` | Partially Implemented（工作台命名空间已设计，跨设备隔离仍依赖本地存储） |
| 越权读取 | 其他本地用户访问浏览器数据 | 建议设置加密口令；明文家谱副本提示风险；DNA 默认要求加密保存 | Partially Implemented |
| 删除不彻底 | 用户删除后残留缓存/备份/物理介质 | 提供删除扩展层、清理密文与内存；`deletion_boundary_statement` 明确不可保证项（浏览器缓存、已下载文件、物理覆写） | Implemented（含诚实边界） |
| API Key 泄漏 | 前端写死模型 Key | 规则禁止前端存 Key；Key 仅本地服务/用户后端管理 | Planned（真实网关未实现） |
| 在世亲属敏感发现 | 非亲生/收养/亲子争议自动公开 | 默认私密待审核，不自动写入报告或结论 | Implemented（规则与提示） |
| 医疗/保险/执法滥用 | 用于疾病风险、保险核保、执法取证 | 明确禁止用途；`reject_prohibited_use` 拒绝 | Implemented |

## 三、合规提醒（非法律意见）

- 中国《人类遗传资源管理条例》及实施细则（2026-11 公布）对采集、保藏、利用、对外提供与知情同意提出要求；涉及中国人类遗传资源或跨境处理须按实际业务进行法律评估，不能默认所有 DNA 数据处理都不受监管。
- 中国个人信息保护要求：最小必要、告知同意、删除权、跨境传输评估。
- GDPR：遗传数据为特殊类别个人数据，需合法依据、数据主体权利与 DPIA。
- 美国 GINA：保护健康保险与就业，但不覆盖寿险、长期护理险、残疾保险等所有情形，不得宣传为全面保障。
- 跨境数据传输：评估目的地法律与接收方；本仓库无真实 DNA 数据，不构成法律意见。

## 四、默认规则

- DNA 原始资料默认本地保存与加密。
- 不向外部 AI 模型自动发送 DNA 原始数据。
- DNA 资料必须有独立授权记录（`ConsentRecord`）。
- 默认使用脱敏 Kit ID 与匹配 ID；显示别名导入时脱敏直接标识符。
- 用户可随时查看、导出、删除 DNA 数据与撤回授权。
- 不将 DNA 数据放入公开 GitHub 仓库、公开 Obsidian 仓库或 GitHub Pages。
- 涉及在世亲属、收养、亲子关系争议等敏感结果，私密、显式授权、人工确认。
- 不提供疾病风险推断或医疗诊断。

## 五、安全测试与残余风险

已覆盖测试：原始基因型拒绝、脱敏、云端摘要边界、禁止用途、同意状态、加密往返、弱 KDF 拒绝、删除扩展层不影响家谱、Prompt Injection、12 个 DNA Evals。残余风险：浏览器/操作系统缓存与交换文件、已导出备份、外部第三方数据、未做第三方密码学审计、工作台 DNA 数据加密尚未做真机渗透测试。未经安全审查，DNA 功能不标记为生产可用。
