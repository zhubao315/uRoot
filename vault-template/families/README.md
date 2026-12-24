# 家庭与婚姻

家庭记录描述伴侣关系与子女关系。`relation_type` 区分亲生、收养、继子女、抚养、嗣子与承祧；非亲生关系必须写明来源与说明。`residence_type: uxorilocal` 表示入赘/从妻居。

## 使用说明

- 在本文件夹新建 Markdown 文件，文件名以稳定 ID 开头（例如 `P000001-姓名.md`）。
- 模板位于 `../_templates/`；复制模板后先分配新 ID，不要复用已作废的 ID。
- 不确定的字段写 `null`、`unknown` 或保留原文，不要猜测日期、机构、藏卷号或关系。
- 新增或修改后运行 `scripts/validate-vault <你的库目录>` 检查引用与规则。
