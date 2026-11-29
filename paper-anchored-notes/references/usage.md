# 逐项核对短片段

需要 Python 3.8+。把从实际资料取得的最小页、段、表单元文本记录于 anchors.json，键为可找回的定位，值是按实际阅读顺序提取的文字。把需要复核的 notes.json 记录写成数组，各项含 note_id、anchor、quote。执行 python scripts/check_anchors.py anchors.json notes.json。

脚本对正常换行和空白做折叠检查。扫描图表或表格重排需要人工或 Agent 回看页面。片段匹配来自该位置，语义是否相符需另查。最小示例：anchors.json 的 PDF:p7:Table2:row3 含 “Matched set, 28 samples”。笔记引用该位置并使用同一短语可通过，引用 p8 或把 28 改成 82 会报告失败。示例为虚构。
