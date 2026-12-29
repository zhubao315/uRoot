# 文献质量分级与授权审阅

> 依据 `scripts/uRoot/data_hub/literature.py` 的 `classify_quality_level` 与 `check_citation_integrity`。

## 质量分级

- Peer-reviewed Article / Review / Preprint / Dataset Descriptor / Book / Monograph / Archive Finding Aid / Government Report / Thesis / Historical Primary Source。
- 记录来源权威性、出版状态、审稿状态与引用信息。

## 授权处理

- 书目元数据可批量导入（DOI/题名/作者/期刊/日期/引用/许可信息）。
- 摘要不默认视为可自由转载内容；仅当 `abstract_rights` 明确允许时保存。
- 全文仅在明确具有允许文本挖掘与再利用权限时获取；付费或受限论文只存 DOI、引用与外链。

## 当前状态

- 6 篇种子文献为 `desk_checked` 书目事实，`abstract_rights: not_reproduced`。
- OpenAlex/Crossref/PubMed/Europe PMC/DataCite 连接器为离线计划态，未执行在线同步。
