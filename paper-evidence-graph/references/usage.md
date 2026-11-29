# 有向图和原文定位

Python 3.8+。graph.json 含 nodes 与 edges 数组。节点记录 id、label、type，边记录 id、source、target、relation、polarity、scope、locator、quote。anchors.json 把实际抽取的短原文以定位为键保存。执行 python scripts/export_graph.py graph.json anchors.json evidence.graphml。关系、限制和证据以 GraphML 边属性保存，节点与边的源 ID 保持稳定。

虚构示例：A“低负载试验”在表2第3行报告 B“延迟”降低12 ms，边从 A 到 B，关系为“报告降低”，scope 界定低负载。图只说明相应论文结果。定位和源句的匹配不能代替对关系语义的判断。

## 节点证据与实际查询

节点可带 `evidence` 数组，每项含 `locator` 和 `quote`。正式任务每个实质节点需有证据时使用 `--require-node-evidence`。输入含多个论文且段落 ID 重复时，定位写成 `source_id/paragraph_id`，并在原始数据中保留这两个字段及来源事实。节点可保留多篇论文各自的证据。

将查询写成 JSON 数组，例如 `[{"id":"low-load","where":{"source":"A","relation":"reports_decrease"}}]`。执行 `python scripts/query_graph.py evidence.graphml queries.json matched.json`。过滤条件是全满足的精确匹配，支持 source、target、relation、polarity、scope 与 locator。结果含匹配子图及证据，`not_in_graph` 只表示当前图无匹配。用题面指定的语义查询语言时，仍按其标准执行并记录结果。

[GraphML 格式](http://graphml.graphdrawing.org/primer/graphml-primer.html)

[NLM JATS 段落定义](https://jats.nlm.nih.gov/publishing/tag-library/1.4/element/p.html)
