# 指南核验与维护 / Archive Maintenance

> 适用：维护 45 篇档案指南（24 篇上游冻结 + 21 篇新增），更新核验状态、日期与链接，处理上游同步。  
> 相关：[spec/03 档案覆盖](../spec/03_archive_coverage.md)、[spec/upstream_archives_sha256.txt](../spec/upstream_archives_sha256.txt)、[提示词 20](../prompts/20-archive-maintenance-review.md)、[复核卡 20](../review-cards/20-archive-maintenance-review.md)

## 两类指南，两套规则

### 1. 上游 24 篇（冻结）

- 路径：`archives/*.md`（根目录下 24 个文件）。
- 规则：**逐字节保留**；不改写、不增删、不“顺手修链接”。哈希基线在 `spec/upstream_archives_sha256.txt`，`scripts/validate-archives` 与 CI 校验。
- 它们的时效性由原作者与历史版本负责；本仓库在 [UPSTREAM.md](../UPSTREAM.md) 说明来源与同步策略。
- 如上游更新：见下文“上游同步”。

### 2. 新增 21 篇（维护对象）

- 路径：`archives/chinese/**`（9 篇）与 `archives/diaspora/**`（12 篇）。
- 每篇必须有 frontmatter 与 19 个固定二级标题（见 [spec/03](../spec/03_archive_coverage.md)），正文 ≥1800 字符，≥2 个 `http(s)` URL，且 `official_domains` 每个域名在正文出现。
- 核验状态：
  - `verified`：已实际访问入口并核对检索/开放/收费/复制等规则 → 必须填 `last_verified` 日期。
  - `desk_checked`：已桌面核对官方域名与公开入口，但未逐馆实测 → `last_verified: null`。
  - `needs_verification`：入口不稳/信息过期/关键事实待确认 → `last_verified: null`。
- 当前 21 篇全部为 `desk_checked`、`last_checked: 2026-12-24`、`last_verified: null`（`verified_new=0`）。这是诚实起点，不应为“好看”而升级。

## 为什么不能写死费用、邮箱、开放时间

- 费用（复印/检索/证明/调档）与开放时间常变；不同身份（本人/亲属/研究者/海外申请）规则不同。
- 公开网页上的邮箱/电话可能变更，且容易变成垃圾信息目标；本仓库不编造具体联系邮箱或电话。
- 正确写法：说明“通常涉及哪些收费类型”“通过哪类官方入口/页面查询当前联系方式与收费”“需要哪些身份/关系证明（以机构最新答复为准）”；必要时写“测试环境无法打开，未验证”。
- 不声称“馆藏一定包含某类记录”；写“可能藏有/通常可查/需先查目录确认”。

## 核验记录怎么写

每篇的 `## 最近核验` 必须包含：

```markdown
## 最近核验

- 桌面核对日期：2026-12-24（`last_checked`）。
- 已核对：官方域名、主页/入口、公开的目录或说明页面（列出实际打开的入口类型）。
- 未能核验：在构建环境访问失败/被拒/超时的域名或页面（写清状态，如 DNS 失败、403、超时），以及费用、账号、复制许可、开放年份等需人工确认的规则。
- 核验状态：`desk_checked`（`last_verified: null`）；未做逐馆实测，未确认馆藏可用性。
- 下次建议核对：列出 1–3 个优先确认点。
```

规则：

- 只写你实际看到的内容；测试环境打不开 ≠ 机构不存在；首页能打开 ≠ 馆藏可检索。
- 不把“据某指南/听说”写成已核验。
- 网络探测只是线索，不是核验完成；`verified` 需要逐项人工确认并记录日期。
- 更新 `last_checked` 时，同步更新 `verification_note` 与 `## 最近核验`。

## 维护步骤（新增指南）

1. 复制现有指南结构，保持 19 个 H2 顺序（校验器检查名称与顺序）。
2. 新写 frontmatter：`title`、`region`、`scope`、`guide_type: chinese_archive_guide`、`languages`（非空）、`verification_status`、`last_checked`、`last_verified`、`official_domains`、`verification_note`。
3. 只写官方域名与可核实入口；每个 `official_domains` 条目必须出现在正文 URL 中。
4. 费用、账号、影像获取、远程/到馆/代办等章节按“类型 + 确认路径”写，不编造具体金额或私人联系方式。
5. 在 `archives/README.md` 三入口索引加入链接（小写路径、不带 `archives/` 前缀的展示可读性按现有风格），并更新 `spec/03` 与测试计数。
6. 运行：
   ```bash
   scripts/validate-archives
   scripts/validate-repo --no-links
   ```
7. 在 `CHANGELOG.md` 记一条；涉及发布时更新 `spec/acceptance-report.md`。

## 维护步骤（修订现有指南）

1. 先判断是否真的需要改：链接失效、机构更名、规则变化、读者反馈错误。
2. 打开官网核对；保留可用于引用的稳定入口（首页/目录页优先于深层动态链接）。
3. 修改正文与 frontmatter；更新 `last_checked`；若完成实际核验，填 `last_verified` 并改 `verified`。
4. 不得为了“通过校验”删掉某个必需章节、编造 URL 或改变 `verification_status` 规则。
5. 运行 `scripts/validate-archives` 与 `scripts/validate-repo`。
6. 中文/繁体/英文入口（如 README）若涉及名称变化，同步更新。

## 季度抽样复核

| 步骤 | 内容 |
|---|---|
| 抽样 | 每季度选 6–8 篇（覆盖大陆、港澳台、海外不同网络环境） |
| 可达性 | 逐一打开 `official_domains` 与正文关键 URL；记录状态码/重定向/验证码/地域限制 |
| 内容 | 检查机构更名/合并、入口改版、收费或账号规则说明变化、已下线目录 |
| 更新 | 只改已确认的内容；更新 `last_checked` 与 `## 最近核验`；真正完成核对的可升 `verified` |
| 汇报 | 把可达/不可达与未核验项写入当次 PR/发布说明；不掩盖失败 |

> 注：测试环境的 HTTP 探测结果只代表当时当地网络；不能据此断言机构永久下线，也不能据此升级为 `verified`。

## 上游同步（必要时）

1. 查看 `git log upstream/main` 或上游仓库新提交，判断是否涉及 24 篇基线或新指南。
2. 若只是上游其他文件变化：本仓库不保留那些文件，忽略即可，保持哈希不变。
3. 若上游修改了某篇基线指南：
   - 不直接覆盖本地；先评估变化（链接修复、事实更新、结构变化）。
   - 在单独提交中同步文件 → 重新生成 `spec/upstream_archives_sha256.txt` → 运行 `scripts/validate-archives` 与测试 → 在 `UPSTREAM.md` 与 `CHANGELOG.md` 记录上游 commit 与原因。
   - 哈希清单更新是显式维护事件，必须在 PR 说明并人工复核。
4. 若上游新增指南：决定是否纳入基线（更新清单、`archives/README.md`、`spec/03`、抽样测试），或仅在 `UPSTREAM.md` 记录未纳入原因。
5. 永不把本仓库新增的 21 篇与上游基线混在一起计算哈希。

## 常见失败与修复

| 症状 | 原因 | 修复 |
|---|---|---|
| `validate-archives` 报哈希不符 | 误改上游指南或换行/编码变化 | `git checkout` 恢复基线；不要重排文件 |
| 报缺少/错序章节 | 编辑时删改 H2 标题 | 按 19 章固定名称与顺序补回 |
| 报 `official_domains` 未出现 | frontmatter 域名与正文 URL 不一致 | 统一域名（可含 `www` 与否需一致）或删去无依据域名 |
| 报 `verified` 缺 `last_verified` | 升级状态但未填日期 | 补真实核验日期，或改回 `desk_checked` |
| 报正文过短/URL 太少 | 内容被截断或写成占位 | 补全实际内容与官方入口；不得用 `example.com` 占位 |
| 隐私审计命中 | 正文含邮箱/手机号/真实路径等 | 改为机构页面指引，不写具体联系方式；确有必要时放 `.private/`（不提交） |
