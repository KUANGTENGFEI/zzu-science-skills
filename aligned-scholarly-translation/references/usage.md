# 逐段双语复验

脚本用 Python 3.8+。材料的原译成对放到 pairs.json，每条含 id、before、after、protected。最后一项列按任务规定逐字保留的标签、单位或公式。默认同时核对数字，不支持自动判定语义、规范化数值和翻译质量。任务允许对数字格式重新排版，且已经人工复核时，可以设置 check_numbers 为 false，字面保护继续运行。

命令为 python scripts/verify_spans.py pairs.json。示意：段 ID 方法-3 的原句 “The 2.5 ms increase was not significant [Y1].” 与中文译文，保护 “2.5 ms”和“[Y1]”，语义复核另外检查“未达显著”。合成示例用于说明接口。
