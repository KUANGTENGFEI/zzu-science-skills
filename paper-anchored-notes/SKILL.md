---
name: paper-anchored-notes
description: Turn a research paper into reusable structured reading notes, with claims, numbers, methods and limitations bound to actual pages or tables. Use for research summarization and evidence extraction.
---

# 用可复查的锚点做论文阅读笔记

读取实际 PDF、附录与任务字段。发现扫描页、图表、双栏读序或混杂表头时，先渲染发生问题的页，再用 OCR 或实际图像复核。按任务保留文内页码和 PDF 页号的区别，用明确的表名、行列或章节定位。比赛在 /app/output 按真实合同写结果及可编辑笔记。

1. 对照原文区分研究问题、研究对象和样本、方法与关键条件、作者结果、结论及限制，按任务范围交结构化笔记。一个段落同时提到既往结果和本文结果时，分别记录归属。
2. 重要数值和比较须读表题、列标题、组条件和单位。记录可复查页表单元，遇到校正、脚注或附录更正时交代冲突。区分实际观察、统计估计、作者解释、转述和读者推论。
3. 对每条核心笔记保留其最短支持片段、来源文件和锚点。用 [check_anchors.py](scripts/check_anchors.py) 复核可抽取的原句是否实际出现在给定位置，再判断片段是否足以支持笔记的说法。参见 [用法](references/usage.md)。
4. 检查范围之外的内容是否被误充进结果。不可读取、未报告和两处不一致分别记。任务需要横向比较时按同一个问题和可比较的口径组织，不拆成重复摘录。

## 比赛交卷前读回

比赛交付时，在 /app/output/result.json 保留原始 case_id 和 output_contract 的全部指定字段。先保存已能核验的内容，交卷前重新读回结果及其引用的实际文件。按任务字段逐一检查笔记覆盖，关键表格数值保留行、列、单位和短原文。缺失字段使用任务允许的状态。
