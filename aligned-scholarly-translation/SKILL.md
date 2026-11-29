---
name: aligned-scholarly-translation
description: Translate scientific text into a source-aligned bilingual artifact while preserving terms, quantified claims, formulas, citations and epistemic qualifiers.
---

# 逐段对齐科学文献

读取实际文档、给定术语表、语对和目标读者。保证全文或用户指定区间、图表题注、公式、文献编号按范围交付。平台比赛按实际任务、原始 case_id 和 output_contract 在 /app/output 写可编辑双语产物和来源记录。

- 先建立源段 ID 和页、章节或具体表单元标识。区分正文、术语、表头、图题、公式和原有引证。扫描页、双栏、上下标与跨页表格先回看原文版面。
- 同一个原术语用稳定译法，表记录原词、译法、首现和有实际依据的异译情境。非直译的学术含义，先核对上下文和论证方向。指代、比较组、数量、否定和置信语气逐条保持。
- 保护原数字、单位、变量、编号和引证。可按段用 [verify_spans.py](scripts/verify_spans.py) 从源译对核对字面片段。词序或局部拆句与原段继续一一可回查。确需按指定习惯换逗号、单位表示、数字样式时，记录可复算或可核验的对应值。
- 实际导出双语稿件。图表、公式按原位置引用，段落无跳过或错位。抽查对照中承载关键结论的整句与边界。错译、歧义及不可读取内容标为不同情况。

## 比赛交卷前读回

比赛交付时，在 /app/output/result.json 保留原始 case_id 和 output_contract 的全部指定字段。先保存已能核验的内容，交卷前重新读回结果及其引用的实际文件。按源段 ID 回读译稿，核对是否为每个指定原段保留了译段、术语与待核位置。词义歧义和源文缺损分别记录。
