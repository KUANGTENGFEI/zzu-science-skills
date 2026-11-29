# 提取原始片段并回看版面

脚本需要 Python 3.9+ 和 pypdf 4+。安装条件按当前宿主，平台已提供可用 PDF 工具时可直接用相应工具。输入源 PDF，默认保存每页 plain、layout、按 visitor 取到的 fragments 以及缺字检查。可反复传 --page 2 只取指定 PDF 页。坐标是 PDF 用户空间的估计锚点，经过坐标变换、旋转或嵌套表单的页面应以渲染复核。

例如运行 `python scripts/extract_pages.py article.pdf pages.json --page 2 --page 8`。无有效文字的页面会标为 `needs_visual_or_ocr`。

## 扫描页与损坏文本层

运行 `python scripts/ocr_pages.py article.pdf ocr.json --page 8 --lang eng`。需要 Python 3.9+、Poppler 的 `pdftoppm`、Tesseract 5 和指定语言模型。英文用 `eng`，简中混排可用 `chi_sim+eng`，先用 `tesseract --list-langs` 核对。脚本使用 PDF 页号和页框。整页默认自动分版，已确认单一均匀文本块时可试 `--psm 6`。

示意输出中第 8 页为 `ocr_observed`，`text` 含逐行识别草稿，`words` 带词框和置信读数。词框采用渲染图左上原点的 `[left, top, width, height]` 像素坐标，关联同条页面记录的 `image_px`。置信读数用于安排回看顺序。回看实际渲染后再复原分栏、表头与公式。遇到 `no_text_detected`、`ocr_failed` 或缺少工具和语言，先换环境提供的等效工具。仍无法恢复的内容按页记入交付限制。

[pypdf 文字提取及坐标限制](https://pypdf.readthedocs.io/en/latest/user/extract-text.html)

[Tesseract 命令行和 TSV](https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html)
