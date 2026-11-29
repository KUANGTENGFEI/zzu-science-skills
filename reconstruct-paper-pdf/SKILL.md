---
name: reconstruct-paper-pdf
description: Parse research PDFs into traceable page and section text with correct column order, tables, equations, and OCR observations for scanned pages.
---

# 把论文 PDF 还原成可复核结构

从实际 PDF 和给定任务开始。记录输入文件、PDF 页序及版面印刷页码。比赛按 /input/case.json、task.md、资源清单核对合同并写 /app/output，保留 case_id。先按论文版面选择提取方式。

1. 抽样打开封面、首末正文页、换页处、表格和公式所在页。比较普通提取和版面提取。多栏位置经实际页面确认后，按栏处理各自块的顶部到底部，项目标题、跨栏表格、脚注和页眉保留适当角色。可用 [extract_pages.py](scripts/extract_pages.py) 得到页级文字、按坐标标识的原始片段和待复核页。详见 [用法](references/usage.md)。
2. 对复杂表，先读题注、跨列层级和单位。把合并表头转成字段层级，逐列核对分组以及缺值，跨页续表核对表编号；按题需交 Markdown、HTML 或结构化数据。对公式另查原图中的上标、下标和符号，记录无法确定的字符。
3. 无文本层或文本层与版面不符时，用 [ocr_pages.py](scripts/ocr_pages.py) 渲染并识别实际页面，或用环境提供的等效工具。输出中的词框用于定位原页，数字、单位、公式和低置信片段逐项回看。旋转、分栏读序、识别失败和字符损失按页登记。
4. 按合同保存可读结果、章标题层级、对象类型和关联。如同页有多个对象，定位到表号、公式号或区块。逐项比较实际原页。只要会影响后续复现，把缺页、缺字段、合并歧义和不可靠 OCR 明确写进 result.json。

## 比赛交卷前读回

比赛交付时，在 /app/output/result.json 保留原始 case_id 和 output_contract 的全部指定字段。先保存已能核验的内容，交卷前重新读回结果及其引用的实际文件。复核报告按 PDF 页号列出已提取、已用 OCR 回读和待核页。图表或公式的观察值回到对应页、区块或行列。
