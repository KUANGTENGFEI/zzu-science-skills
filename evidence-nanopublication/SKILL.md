---
name: evidence-nanopublication
description: Split research claims into atomic, qualified statements and trace each one to its precise evidence, producing auditable structured nanopublications from supplied material.
---

# 将科研断言与原证据逐条对应

读取实际论文与补充材料，按任务要求交断言条目、精确引用位置、证据片段、来源书目和置信依据。平台执行常见入口 /input/case.json 和 task.md。结果写入 /app/output，原始 case_id 与 output_contract 照实遵守。

1. 先确定可以独立判断的最小断言。每条说明主体、谓词、客体、关系方向、条件和范围。对于数值，附量纲、比较组、时间和分母。相关、推测、阴性结果、统计不确定性及文章作者归属按实际材料保持。
2. 证据从支持同一断言的正文、表、图或补充材料中实际取用。记录文件、页表行列号、具体材料层级与引用范围。一个片段不足时用多个片段，逐项解释作用。段首概括与表头都需要结合限制一起读。
3. 将证据的原句与断言的转述分别保存。数字保留在正确条件下。对不支持的候选断言，缩小结论或按任务登记缺证，不给伪造出处或置信百分数。主体、客体和同名概念先消歧。
4. 按合同结构化。需要 TriG 时，可用 [export_nanopubs.py](scripts/export_nanopubs.py) 逐条从已核实的证据生成四个命名图。见 [用法](references/usage.md)。工具验证片段是否出现及结构是否齐全，证据是否蕴含该断言由你逐条复看。
5. 用证据定位独立回查整份产物。检查每个条目的标识唯一、证据方向正确、来源和实际读到的位置完整。只交本地文件。

## 比赛交卷前读回

比赛交付时，在 /app/output/result.json 保留原始 case_id 和 output_contract 的全部指定字段。先保存已能核验的内容，交卷前重新读回结果及其引用的实际文件。回读导出文件，逐条对上断言标识、证据定位和命名图连接。保留缺证条目的实际处理状态。
