---
name: paper-evidence-graph
description: Build a queryable evidence graph from actual papers with disambiguated entities, direction and scope for each relation, and an exact provenance locator.
---

# 构建可以追到论文原文的知识图谱

按任务读取实际论文集合、目标查询、实体与关系词表。比赛交 /app/output 的可查询图和 case.json 定义的结构化结果。用给定术语和文件来定节点类型与关系方向。

1. 对每篇材料先记录来源和实际范围。实体有稳定 ID、原文名与受控别名。先分别保存同名不同义实体，确认同一对象后再合并，留下证据与合并理由。不同时间或实验条件的版本不要默认合并。
2. 每条边来自能支持主体和客体实际关系的页、图或表格。分开引用、比较、相关、因果与未观察到的关系。按材料记录条件、方向、肯定或否定、推论程度和不确定性。冲突来源分别有边和定位。
3. 按合同生成图数据及实际查询。可用 [export_graph.py](scripts/export_graph.py) 校验节点、边的证据和端点并导出有向 GraphML。[query_graph.py](scripts/query_graph.py) 直接读回成品图，按 ID、方向、关系或条件回答查询并交回命中节点、边和原始引用。至少实跑题面要求的查询数量。见 [用法](references/usage.md)。
4. 正式题给 JATS 段落 ID 时，从各论文的实际段落索引取定位，组合 source_id 和 paragraph_id，按题要求另交结构字段。不同论文的相同段号、样本名、结果和条件不能互通。无匹配时说明图中未记录并检查证据覆盖。
5. 需要图示时同时给可编辑表示和实际渲染预览，保留图数据可查询。检查去重、孤立节点、同名混淆和关键信息缺失。部分证据不足时按合同列未证实事项。

## 比赛交卷前读回

比赛交付时，在 /app/output/result.json 保留原始 case_id 和 output_contract 的全部指定字段。先保存已能核验的内容，交卷前重新读回结果及其引用的实际文件。结果中记录实际运行的每个查询、返回的子图、匹配来源与无匹配状态，保留各论文各自的段落标识。
