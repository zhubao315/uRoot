# 来源独立性与来源链规格（Source Independence）

- 代码：`scripts/uRoot/research/evidence.py`（`build_independence_map`、`source_ids_for`、`audit_evidence`）
- 关联：[gps-evidence-framework.md](gps-evidence-framework.md)、[agentic-research-architecture.md](agentic-research-architecture.md)

## 1. 为什么必须审计来源独立性

家谱研究最常见的假互证是「一个错误被转抄十次后看起来像十条证据」。例如同一份清代族谱原卷：藏家拍了一张照片、扫描成 PDF、做了电子转录、又被商业网站抓取为索引、AI 又把索引总结成一段摘要——它们看似 5 个来源，实质只有 **1 个独立见证**。`build_independence_map()` 的目标就是把这种同源派生网络识别出来。

## 2. 三层归并规则（并查集 union-find）

`build_independence_map(sources)` 先调用 `normalize_source()` 把输入规范化为统一记录，然后对 `source_id` 集合做并查集合并，**按以下三条规则取并集（任一规则命中即合并）**：

1. **共享 `independence_group`**：凡显式填入相同非空 `independence_group` 的来源属于同一独立组；未填时默认独立组为 `GROUP-<source_id>`（只有 researcher 明确标注同组或派生关系才合并，不会仅因同姓氏而合并）。
2. **完全相同二进制哈希（`sha256`）**：非空 `sha256` 完全一致的来源是同一文件或字节级复制品（如同一张原图存了两次不同文件名），永不重复计独立。
3. **派生链 `derived_from` 传递闭包**：`derived_from` 列表中的元素可以是另一来源的 `source_id` 或 `artifact_id`（引擎同时建立 `artifact_id -> source_id` 索引解析引用）。若索引 B 声明 `derived_from: [原图A]`、转录 C 声明 `derived_from: [索引B]`，并查集把 A、B、C 合并到同一个根，**即使 B、C 的 `independence_group` 字符串写的不一样也会被传递合并**。

典型跨案例实测（已在 A/B/C 端到端与 E02/E36 验证）：
- 案例 C 中北美舱单原图 `SRC-C-MAN`（`GRP-C-MANIFEST`）与商业数据库索引 `SRC-C-IDX`（`GRP-C-COMMERCIAL-IDX`）具有不同的 `independence_group` 文本，但因 `SRC-C-IDX.derived_from = ["SRC-C-MAN"]`，两者归入同一根组，联合引用的 `independent_count == 1`。
- 案例 B 中教会簿页面 `SRC-B-KB` 与其在线索引 `SRC-B-IDX` 同理归并；教会簿与法院遗产簿（`SRC-B-DOM`）无派生关系且分属独立记录传统，是两个独立组。

## 3. 循环派生检测

构建 `derived_from` 有向边（排除自指 `A -> A` 的平凡自环但不排除其在任务语义外另查）后，算法运行标准 DFS 三色标记（未访问 0 / 当前栈中 1 / 完成 2）检测有向环：

- 任何非平凡环（如 `X -> Y -> X`）被记录到返回的 `cycles` 列表（元素为环上节点列表，例如 `[["X", "Y"]]`）。
- 出于「宁可保守归并、绝不虚增独立性」的原则，有环的节点仍通过并查集归并为一个独立根，并在 `audit_evidence()` 的 `warnings` 中给出 `检测到 derived_from 循环依赖（已保守并组）` 警告，同时 `audit_evidence.ok` 置为 `False` 提醒研究者修正元数据。

## 4. 独立根与计数

并查集根采用字典序较小 ID 作为规范根（`independent_root`），确保跨进程可复现。返回结构：

```text
roots: {source_id: independent_root}
groups: [[排序后的同组成员 source_id 列表], ...]  # 按组首排序
group_count: 独立组数量
cycles: [[环上 source_id], ...]
sources: {source_id: normalized_source}
```

`evaluate_claim` 计算 `independence_roots = sorted({roots[sid] for sid in cited_ids})`，`independent_count = len(independence_roots)`：

- 引用同一组内 3 个不同 `source_id`（原卷+翻拍+转录），`independent_count` 为 1，绝不满足 `analysis_correlation` 要求的 `>=2`。
- 引用来源时既支持直接填 `source_id` 也支持填 `artifact_id`（`source_ids_for` 会把 artifact_id 解析回对应 source_id），避免「换个编号重复引用同一物」绕过审计。

## 5. 与来源链字段（artifact → image → index → transcript）的配合

方法链「原始记录 → 数字影像 → 索引 → 转录 → 转载 → AI 分析」在数据上用以下字段表达：

- `originality` 描述该条记录处于链条哪一环（`original` / `image-of-original` / `official-copy` / `index` / `transcript` / `derivative`）。
- `derived_from` 指向链条上游更近的来源（索引指向原图、转录指向原图或索引）。
- `artifact_id` + `sha256` 绑定具体图像/文件载体；`evidence_crop` 的 sidecar JSON 同时记录裁剪图 sha256 与原图 `source_artifact.sha256`（并强制 `source_preserved: true`）。
- 引用索引而非原件时，即便核验完成，也因 `index_only` 规则最多只能得到 `Possible`（详见 GPS 规格第 4 节）。

## 6. 审计视图

Case `registers/sources.csv` 的列 `independence_group` 与 `independent_root` 并排展示原始标签与计算归并后的根，研究者一眼可看出「标签不同但根相同」或「同源标签归组」情况。测试覆盖：`scripts/tests/test_gps_evidence.py`（含共享组、跨组派生传递、同 sha256、循环链四个测试用例）及 Eval `E02`。
